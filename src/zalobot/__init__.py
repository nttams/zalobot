"""zalobot: a typed Python client and bot framework for the Zalo Bot Platform.

Official API docs: https://bot.zaloplatforms.com/docs/
"""

from zalobot._core import FileInput, RetryPolicy
from zalobot.client import AsyncBot, Bot
from zalobot.dispatcher import AsyncContext, Context, Dispatcher, Router, WebhookActiveError
from zalobot.errors import (
    BadRequest,
    ChatNotAllowed,
    FileTooLarge,
    Forbidden,
    InvalidChat,
    InvalidFileUrl,
    InvalidPhoto,
    InvalidSticker,
    InvalidVoice,
    NetworkError,
    NotFound,
    ProhibitedContent,
    QuotaExceeded,
    ServiceUnavailable,
    TestWebhookLimitExceeded,
    TimedOut,
    Unauthorized,
    UnsupportedFileFormat,
    ZaloError,
)
from zalobot.filters import F, Filter
from zalobot.text import Color, Size, Text, split_text
from zalobot.types import (
    BotInfo,
    Chat,
    ChatAction,
    ChatType,
    EventName,
    Message,
    ParseMode,
    SentMessage,
    Update,
    User,
    WebhookCheck,
    WebhookInfo,
    strip_mention,
)
from zalobot.webhook import AsyncWebhookHandler, WebhookHandler

__version__ = "0.1.0"

__all__ = [
    "AsyncBot",
    "AsyncContext",
    "AsyncWebhookHandler",
    "BadRequest",
    "Bot",
    "BotInfo",
    "Chat",
    "ChatAction",
    "ChatNotAllowed",
    "ChatType",
    "Color",
    "Context",
    "Dispatcher",
    "EventName",
    "F",
    "FileInput",
    "FileTooLarge",
    "Filter",
    "Forbidden",
    "InvalidChat",
    "InvalidFileUrl",
    "InvalidPhoto",
    "InvalidSticker",
    "InvalidVoice",
    "Message",
    "NetworkError",
    "NotFound",
    "ParseMode",
    "ProhibitedContent",
    "QuotaExceeded",
    "RetryPolicy",
    "Router",
    "SentMessage",
    "ServiceUnavailable",
    "Size",
    "TestWebhookLimitExceeded",
    "Text",
    "TimedOut",
    "Unauthorized",
    "UnsupportedFileFormat",
    "Update",
    "User",
    "WebhookActiveError",
    "WebhookCheck",
    "WebhookHandler",
    "WebhookInfo",
    "ZaloError",
    "__version__",
    "split_text",
    "strip_mention",
]
