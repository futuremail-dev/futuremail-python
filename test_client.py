import json
import unittest
from io import BytesIO
from unittest.mock import Mock
from urllib.error import HTTPError
from futuremail import FutureMail, FutureMailError


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.fm = FutureMail("test")
        self.fm._opener = Mock()

    def test_send(self):
        response = BytesIO(b'{"id":"msg_test"}')
        response.status = 201
        self.fm._opener.open.return_value = response
        self.assertEqual(self.fm.send(sender="hello@example.org", to="me@example.org",
                         text="hello", subject="Test", idempotency_key="one")["id"], "msg_test")
        req = self.fm._opener.open.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.futuremail.dev/v1/emails")
        self.assertEqual(json.loads(req.data)["from"], "hello@example.org")
        self.assertEqual(req.get_header("Idempotency-key"), "one")

    def test_wait(self):
        response = BytesIO()
        response.status = 204
        self.fm._opener.open.return_value = response
        self.assertIsNone(self.fm.wait_for_email(sender="me@example.org", timeout=5))
        self.assertIn("from=me%40example.org", self.fm._opener.open.call_args.args[0].full_url)

    def test_error(self):
        self.fm._opener.open.side_effect = HTTPError("", 429, "", {},
            BytesIO(b'{"error":{"code":"send_limit_reached","message":"limit"}}'))
        with self.assertRaises(FutureMailError) as error:
            self.fm.get_email("msg_test")
        self.assertEqual(error.exception.code, "send_limit_reached")
