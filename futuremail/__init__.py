"""Synchronous FutureMail client for Python 3.10+."""
import json
import os
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


class FutureMailError(Exception):
    def __init__(self, status, code, message):
        self.status = status
        self.code = code
        super().__init__(message)


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class FutureMail:
    def __init__(self, api_key=None, *, base_url=None):
        self.api_key = api_key or os.environ.get("FUTUREMAIL_API_KEY")
        if not self.api_key:
            raise ValueError("Set FUTUREMAIL_API_KEY or pass api_key")
        self.base_url = (base_url or os.getenv("FUTUREMAIL_API_URL") or "https://api.futuremail.dev").rstrip("/")
        self._opener = build_opener(_NoRedirect())

    def _request(self, path, data=None, *, idempotency_key=None, timeout=30):
        headers = {"Authorization": f"Bearer {self.api_key}", "Accept": "application/json"}
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key
        if data is not None:
            headers["Content-Type"] = "application/json"
        request = Request(self.base_url + "/v1/" + path,
                          data=None if data is None else json.dumps(data).encode(),
                          headers=headers)
        try:
            with self._opener.open(request, timeout=timeout) as response:
                return None if response.status == 204 else json.load(response)
        except HTTPError as exc:
            with exc:
                try:
                    error = json.load(exc)["error"]
                    code, message = error["code"], error["message"]
                except (ValueError, KeyError, TypeError):
                    code, message = "http_error", str(exc.reason)
            raise FutureMailError(exc.code, code, message) from exc

    def send(self, *, to, subject, sender=None, idempotency_key=None, **fields):
        if sender:
            fields["from"] = sender
        return self._request("emails", dict(fields, to=to, subject=subject),
                             idempotency_key=idempotency_key)

    def get_email(self, message_id):
        return self._request("emails/" + quote(message_id, safe=""))

    def list_emails(self, **filters):
        return self._request("emails?" + urlencode(filters))

    def reply(self, message_id, *, idempotency_key=None, **fields):
        return self._request("emails/" + quote(message_id, safe="") + "/reply",
                             fields, idempotency_key=idempotency_key)

    def wait_for_email(self, *, sender=None, timeout=60, **filters):
        if sender:
            filters["from"] = sender
        filters["timeout"] = timeout
        return self._request("emails/wait?" + urlencode(filters), timeout=timeout + 10)

    def create_agent(self, name, **fields):
        return self._request("agents", dict(fields, name=name))
