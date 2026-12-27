# FutureMail for Python

A synchronous Python 3.10+ client for the [FutureMail API](https://futuremail.dev/developers).
Send, list, retrieve and reply to messages, wait for incoming mail, and create agents.
The client uses the Python standard library.

## Install from [PyPI](https://pypi.org/project/futuremail-sdk/)

```sh
pip install futuremail-sdk
```

With uv, run `uv add futuremail-sdk`. Import the client from `futuremail`.

## Build from source

Clone this repository and run the following commands from its root.

```sh
python3 -m unittest
uv build
```

In your application, run `uv add /path/to/futuremail-python` with the path to this checkout.

## Send a test email

Set `FUTUREMAIL_API_KEY` on the server and replace the sender with an address on your verified domain.
The test recipient simulates delivery.

```python
from futuremail import FutureMail

client = FutureMail()
message = client.send(
    sender="hello@yourdomain.com", to="delivered@test.futuremail.dev",
    subject="Test", text="Hello"
)
print(message["id"])
```

Use `client.wait_for_email(timeout=30)` to wait for an inbound message. A timeout returns `None`.
API errors raise `FutureMailError` with a status and code. Set `FUTUREMAIL_API_URL` to override the default `https://api.futuremail.dev` endpoint.

## Source and license

This repository mirrors [FutureMail on Durango Source](https://durango.sh/source/complexia/futuremail-python).
The tests use simulated responses. Licensed under [MIT](LICENSE).
