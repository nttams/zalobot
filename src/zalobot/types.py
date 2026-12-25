"""Typed views of the Bot API's JSON (https://bot.zaloplatforms.com/docs/).

Every object keeps the JSON it was built from in ``raw``, so a field Zalo adds later is still reachable before this
library knows about it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

JSON = dict[str, Any]


class EventName(StrEnum):
    TEXT = "message.text.received"
    IMAGE = "message.image.received"
    STICKER = "message.sticker.received"
    VOICE = "message.voice.received"
    FILE = "message.file.received"
    LINK = "message.link.received"
    # The sender is in a protected group (children, people with disabilities, ...): Zalo withholds the content.
    UNSUPPORTED = "message.unsupported.received"


class ChatType(StrEnum):
    PRIVATE = "PRIVATE"
    GROUP = "GROUP"  # in a group, the bot receives replies to its own messages and @mentions


class ChatAction(StrEnum):
    TYPING = "typing"
    UPLOAD_PHOTO = "upload_photo"  # "coming soon" in the docs


class ParseMode(StrEnum):
    MARKDOWN = "markdown"
    HTML = "html"


def strip_mention(text: str, bot_name: str) -> str:
    """Remove a leading ``@bot_name`` group mention from ``text`` (case-insensitive).

    >>> strip_mention("@Bot MyShop /help", "Bot MyShop")
    '/help'
    """
    clean_name = bot_name.strip().lstrip("@").strip()
    if not clean_name:
        return text
    pattern = re.compile(rf"^\s*@{re.escape(clean_name)}(?=$|[\s,:])[\s,:]*", re.IGNORECASE)
    return pattern.sub("", text, count=1)


def _split_command(text: str | None) -> tuple[str | None, str]:
    if not text or not text.startswith("/"):
        return None, ""
    parts = text[1:].split(maxsplit=1)
    if not parts:
        return None, ""
    return parts[0].lower(), parts[1] if len(parts) > 1 else ""


def _ms(value: Any) -> datetime | None:
    try:
        return datetime.fromtimestamp(int(value) / 1000, tz=UTC)
    except (TypeError, ValueError, OverflowError):
        return None


def _opt_int(value: Any) -> int | None:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


@dataclass(frozen=True)
class User:
    id: str
    display_name: str = ""
    is_bot: bool = False
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: JSON | None) -> User:
        d = d or {}
        return cls(
            id=str(d.get("id") or ""),
            display_name=d.get("display_name") or "",
            is_bot=bool(d.get("is_bot")),
            raw=d,
        )


@dataclass(frozen=True)
class Chat:
    id: str
    chat_type: str = ChatType.PRIVATE.value
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @property
    def is_private(self) -> bool:
        return self.chat_type == ChatType.PRIVATE.value

    @property
    def is_group(self) -> bool:
        return self.chat_type == ChatType.GROUP.value

    @classmethod
    def from_dict(cls, d: JSON | None) -> Chat:
        d = d or {}
        return cls(id=str(d.get("id") or ""), chat_type=d.get("chat_type") or "", raw=d)


@dataclass(frozen=True)
class Message:
    message_id: str
    date: datetime | None
    from_user: User
    chat: Chat
    message_type: str = ""  # CHAT_TEXT, CHAT_PHOTO, CHAT_STICKER, CHAT_VOICE, CHAT_FILE, CHAT_LINK
    text: str | None = None
    photo_url: str | None = None
    caption: str | None = None
    sticker: str | None = None
    sticker_url: str | None = None  # documented as "sticker_url"; older API payloads sent "url"
    voice_url: str | None = None
    file_url: str | None = None
    file_name: str | None = None
    file_size: int | None = None
    link_url: str | None = None
    title: str | None = None
    description: str | None = None
    thumbnail_url: str | None = None
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: JSON | None) -> Message:
        d = d or {}
        return cls(
            message_id=str(d.get("message_id") or ""),
            date=_ms(d.get("date")),
            from_user=User.from_dict(d.get("from")),
            chat=Chat.from_dict(d.get("chat")),
            message_type=d.get("message_type") or "",
            text=d.get("text"),
            photo_url=d.get("photo_url"),
            caption=d.get("caption"),
            sticker=d.get("sticker"),
            sticker_url=d.get("sticker_url") or d.get("url"),
            voice_url=d.get("voice_url"),
            file_url=d.get("file_url"),
            file_name=d.get("file_name"),
            file_size=_opt_int(d.get("file_size")),
            link_url=d.get("link_url"),
            title=d.get("title"),
            description=d.get("description"),
            thumbnail_url=d.get("thumbnail_url"),
            raw=d,
        )


@dataclass(frozen=True)
class Update:
    """One event, from ``getUpdates`` or a webhook POST (both have the same body)."""

    event_name: str
    message: Message | None
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @property
    def is_text(self) -> bool:
        return self.event_name == EventName.TEXT.value

    @property
    def text(self) -> str | None:
        return self.message.text if self.message else None

    @property
    def command(self) -> str | None:
        """``"/add 50k coffee"`` -> ``"add"`` (lower case); ``None`` for a message that is not a command."""
        word, _ = _split_command(self.text)
        return word

    @property
    def args(self) -> str:
        """The text after the command word (``"50k coffee"``), ``""`` if none."""
        _, rest = _split_command(self.text)
        return rest

    def strip_mention(self, bot_name: str) -> str | None:
        """``self.text`` with a leading ``@bot_name`` group mention removed (``None`` when there is no text)."""
        if self.text is None:
            return None
        return strip_mention(self.text, bot_name)

    @classmethod
    def from_dict(cls, d: JSON) -> Update:
        m = d.get("message")
        return cls(event_name=d.get("event_name") or "", message=Message.from_dict(m) if m else None, raw=d)


@dataclass(frozen=True)
class BotInfo:
    id: str
    account_name: str
    account_type: str = ""
    can_join_groups: bool = False
    display_name: str = ""  # not in the docs; the real API returns it
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: JSON) -> BotInfo:
        return cls(
            id=str(d.get("id") or ""),
            account_name=d.get("account_name") or "",
            account_type=d.get("account_type") or "",
            can_join_groups=bool(d.get("can_join_groups")),
            display_name=d.get("display_name") or "",
            raw=d,
        )


@dataclass(frozen=True)
class SentMessage:
    message_id: str
    date: datetime | None
    message_type: str = ""
    file_name: str | None = None
    file_size: int | None = None
    caption: str | None = None
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: JSON | None) -> SentMessage:
        d = d or {}
        return cls(
            message_id=str(d.get("message_id") or ""),
            date=_ms(d.get("date")),
            message_type=d.get("message_type") or "",
            file_name=d.get("file_name"),
            file_size=_opt_int(d.get("file_size")),
            caption=d.get("caption"),
            raw=d,
        )


@dataclass(frozen=True)
class WebhookCheck:
    """``testWebhook``'s result, also ``setWebhook``'s ``verification``. ``ok`` is whether *your URL* answered 2xx."""

    ok: bool
    url: str
    outcome: str  # webhook.ok, webhook.http.403, webhook.http.404, webhook.http.5xx, webhook.err.tls, ...
    hint: str = ""
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: JSON | None) -> WebhookCheck:
        d = d or {}
        return cls(
            ok=bool(d.get("ok")),
            url=d.get("url") or "",
            outcome=d.get("outcome") or "",
            hint=d.get("hint") or "",
            raw=d,
        )


@dataclass(frozen=True)
class WebhookInfo:
    url: str  # "" when no webhook is set
    updated_at: datetime | None
    verification: WebhookCheck | None = None  # only on setWebhook's answer
    raw: JSON = field(default_factory=dict, repr=False, compare=False)

    @classmethod
    def from_dict(cls, d: JSON | None) -> WebhookInfo:
        d = d or {}
        v = d.get("verification")
        return cls(
            url=d.get("url") or "",
            updated_at=_ms(d.get("updated_at")),
            verification=WebhookCheck.from_dict(v) if v else None,
            raw=d,
        )
