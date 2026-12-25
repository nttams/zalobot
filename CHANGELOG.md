# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/). Before 1.0 a minor version may change the API.

## [Unreleased]

### Added

- `Bot.send_file` and `AsyncBot.send_file` (plus `Context.reply_file` and `AsyncContext.reply_file`) for Zalo's
  `sendFile` API (URL or `multipart/form-data` upload, with optional `file_name` and `caption`), and
  `SentMessage.message_type`, `file_name`, `file_size`, `caption`.
- `multipart/form-data` uploads (`Path`, `bytes`, binary file or `(filename, data[, content_type])` tuple, exported
  as `FileInput`) for `send_photo`, `send_voice` and `send_file`.
- Group chat helpers and docs: `Context.is_group`, `Context.is_private`, `F.mentioned(bot_name)`,
  `strip_mention` / `Update.strip_mention` / `Context.strip_mention`, and `examples/group_bot.py`.
- Incoming file and link events: `EventName.FILE` (`message.file.received`), `EventName.LINK`
  (`message.link.received`), filters `F.file` and `F.link`, `Message` fields `file_url`, `file_name`, `file_size`,
  `link_url`, `title`, `description`, `thumbnail_url`, and `FakeZalo.push_file` / `FakeZalo.push_link`.
- Documented error classes for the full Zalo error table: `ChatNotAllowed` (422), `ProhibitedContent` (423),
  `InvalidPhoto` (424), `InvalidSticker` (425), `TestWebhookLimitExceeded` (426), `InvalidVoice` (428),
  `InvalidFileUrl` (431), `UnsupportedFileFormat` (432), `FileTooLarge` (433), and `ServiceUnavailable` (503,
  retried by `RetryPolicy`).
- `FakeZalo` multipart upload handling and `SentRecord.files`.

### Changed

- `send_voice` docs and comments updated: Zalo now supports voice messages in both 1-to-1 chats and groups.
- `Message.sticker_url` reads both the documented `sticker_url` field and legacy `url` payloads.

## [0.1.0] - 2026-11-08

### Added

- `Bot` (blocking) and `AsyncBot` (asyncio) with every Zalo Bot API method: `get_me`, `get_updates`,
  `set_webhook`, `test_webhook`, `delete_webhook`, `get_webhook_info`, `send_message`, `send_photo`,
  `send_sticker`, `send_voice` and `send_chat_action`, plus `send_long_message`.
- A typed dataclass for every answer, keeping the raw JSON in `.raw`.
- An exception for each documented error code, plus `NetworkError`. The bot token is removed from errors,
  `repr()` and httpx log lines.
- Checks against the documented limits before sending, and an opt-in `RetryPolicy` for quota and network errors.
- `Text`, a builder for `text_styles` with UTF-16 offsets, and `split_text`.
- `Dispatcher` and `Router` with command and message handlers, filters `F` (combinable with `&`, `|`, `~`),
  fallback and error hooks, and duplicate-message protection.
- Long polling (`run_polling`, `start_polling`, `run`) with backoff, a clean stop, and a refusal to start while a
  webhook is set.
- Webhook helpers that work with any framework: `verify_secret`, `parse_update`, `WebhookHandler` and
  `AsyncWebhookHandler`.
- `zalobot.testing.FakeZalo`, an in-memory Bot API for tests. It answers like the real API where the real API
  differs from the docs.
- `InvalidChat` (410) and `BotInfo.display_name`, both seen from the real API but not in the docs.
