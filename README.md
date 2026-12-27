# FutureMail for Python

Install the release with `uv add futuremail-sdk`. Set FUTUREMAIL_API_KEY on your server.

```python
from futuremail import FutureMail

client = FutureMail()
message = client.send(
    sender="hello@yourdomain.com", to="delivered@test.futuremail.dev",
    subject="Test", text="Hello"
)
print(message["id"])
```

Use a sender on your verified domain. The test recipient simulates delivery.
Use `client.wait_for_email(timeout=30)` to wait for a new message. A timeout returns None.
The client raises `FutureMailError` on API errors. It exposes HTTP status and API error code.
