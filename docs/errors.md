# Errors and retries

Every failed call raises a subclass of `zalobot.ZaloError`, with `.code` (Zalo's `error_code`), `.description`
and `.method`:

| Code | Exception | Usually |
|---|---|---|
| 400 | `BadRequest` | missing or invalid parameter |
| 401 | `Unauthorized` | the token expired or is wrong (retrying won't help) |
| 403 | `Forbidden` | Zalo's table says "internal server error" |
| 404 | `NotFound` | malformed path or unknown method |
| 408 | `TimedOut` | the request took too long (`get_updates` turns it into `[]`) |
| 410 | `InvalidChat` | no chat with that id for this bot |
| 422 | `ChatNotAllowed` | the bot is not permitted to send messages to this `chat_id` |
| 423 | `ProhibitedContent` | the message contains sensitive or prohibited language |
| 424 | `InvalidPhoto` | invalid image (`sendPhoto`) |
| 425 | `InvalidSticker` | invalid sticker (`sendSticker`) |
| 426 | `TestWebhookLimitExceeded` | daily `testWebhook` call limit reached |
| 428 | `InvalidVoice` | invalid voice file (`sendVoice`) |
| 429 | `QuotaExceeded` | the bot's monthly message quota was reached |
| 431 | `InvalidFileUrl` | invalid `file_url` (`sendFile`) |
| 432 | `UnsupportedFileFormat` | unsupported file format (`sendFile`) |
| 433 | `FileTooLarge` | file exceeds the allowed size (`sendFile`) |
| 503 | `ServiceUnavailable` | the system is under maintenance, try again later |
| none | `NetworkError` | DNS, TLS, connection or timeout before Zalo answered |

## Checks before sending

These raise `ValueError` without making a request:

- `text` and `caption` must be 1 to 2,000 characters, counted in UTF-16 units as Zalo's Java server counts them
  (most emoji take 2).
- `file_name` must be 1 to 255 characters.
- `secret_token` must be 8 to 256 characters.
- The webhook URL must use `https://`.
- URL strings for `photo`, `voice_url` and `file_url` must be `http(s)` URLs (pass a `Path`, `bytes`, binary file
  or `(filename, data)` tuple for multipart uploads), and voice files/URLs must end in `.aac`.
- Passing both a URL and a file upload (or neither) to `send_voice` or `send_file`.

## Retries

Retries are off by default. Turn them on per bot:

```python
from zalobot import Bot, RetryPolicy

bot = Bot(token, retry=RetryPolicy(attempts=4, base_delay=1, max_delay=30))
```

`QuotaExceeded` (429), `ServiceUnavailable` (503) and `NetworkError` are retried, waiting 1 s, then 2 s, then 4 s.
Other errors are raised at once. Set `retry_network=False` to retry quota and maintenance errors only.

Sends are the exception: after a network error, `send_message`, `send_photo`, `send_sticker`, `send_voice` and
`send_file` are retried only when the request never left (`NetworkError.request_sent` is False: connection refused,
connect or pool timeout). After a read timeout or a dropped connection, Zalo may already have delivered the message,
and a retry would send it twice. Reads (`get_me`, `get_webhook_info` ...) are always safe to retry.

## The token stays secret

The token is part of every request URL. zalobot removes it from error messages and `repr(bot)`, and filters it out
of httpx's request log lines (which log URLs at INFO level). `bot.token` still gives it to you when you need it.
