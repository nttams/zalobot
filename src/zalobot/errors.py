"""Errors raised for a Zalo Bot API answer of ``{"ok": false, "error_code": N, "description": "..."}``.

Codes from the official error table (https://bot.zaloplatforms.com/docs/error-code/). The real API answers errors
with HTTP 200 and the code in the body.
"""

from __future__ import annotations

from typing import Any


class ZaloError(Exception):
    """Any failed Bot API call. ``code`` is Zalo's ``error_code`` (``None`` for a network error)."""

    def __init__(self, code: int | None, description: str, method: str = ""):
        self.code, self.description, self.method = code, description, method
        where = f"{method}: " if method else ""
        super().__init__(f"{where}{code} {description}" if code is not None else f"{where}{description}")


class BadRequest(ZaloError):
    """400: a required parameter is missing or a parameter is invalid."""


class Unauthorized(ZaloError):
    """401: the bot token is expired or invalid. Retrying will not help."""


class Forbidden(ZaloError):
    """403: Zalo's table calls it an internal server error."""


class NotFound(ZaloError):
    """404: malformed path or invalid API name."""


class TimedOut(ZaloError):
    """408: the request took too long. ``getUpdates`` answers it when no message came during its timeout."""


class InvalidChat(ZaloError):
    """410: ``chat_id`` is invalid (no chat with that id for this bot)."""


class ChatNotAllowed(ZaloError):
    """422: the bot is not permitted to send messages to this ``chat_id``."""


class ProhibitedContent(ZaloError):
    """423: the message content contains sensitive or prohibited language."""


class InvalidPhoto(ZaloError):
    """424: the image is invalid (``sendPhoto``)."""


class InvalidSticker(ZaloError):
    """425: the sticker is invalid (``sendSticker``)."""


class TestWebhookLimitExceeded(ZaloError):
    """426: daily ``testWebhook`` call limit reached."""


class InvalidVoice(ZaloError):
    """428: the voice file is invalid (``sendVoice``)."""


class QuotaExceeded(ZaloError):
    """429: the bot's monthly message quota has been reached. Wait before calling again."""


class InvalidFileUrl(ZaloError):
    """431: invalid ``file_url`` (``sendFile``)."""


class UnsupportedFileFormat(ZaloError):
    """432: the file format is not supported (``sendFile``)."""


class FileTooLarge(ZaloError):
    """433: the file exceeds the allowed size (``sendFile``)."""


class ServiceUnavailable(ZaloError):
    """503: the system is under maintenance, try again later."""


class NetworkError(ZaloError):
    """The request never got a Bot API answer (DNS, TLS, connection reset, HTTP timeout).

    ``request_sent`` is False only when the request surely never reached Zalo (the connection or a free
    connection could not be had). When it is True, Zalo may have acted on it: a send may have been delivered.
    """

    def __init__(self, code: int | None, description: str, method: str = "", *, request_sent: bool = True):
        super().__init__(code, description, method)
        self.request_sent = request_sent


_BY_CODE: dict[int, type[ZaloError]] = {
    400: BadRequest,
    401: Unauthorized,
    403: Forbidden,
    404: NotFound,
    408: TimedOut,
    410: InvalidChat,
    422: ChatNotAllowed,
    423: ProhibitedContent,
    424: InvalidPhoto,
    425: InvalidSticker,
    426: TestWebhookLimitExceeded,
    428: InvalidVoice,
    429: QuotaExceeded,
    431: InvalidFileUrl,
    432: UnsupportedFileFormat,
    433: FileTooLarge,
    503: ServiceUnavailable,
}


def from_answer(method: str, answer: dict[str, Any]) -> ZaloError:
    code = answer.get("error_code")
    try:
        code = int(code) if code is not None else None
    except (TypeError, ValueError):
        code = None
    cls = _BY_CODE.get(code, ZaloError) if code is not None else ZaloError
    return cls(code, str(answer.get("description") or "no description"), method)
