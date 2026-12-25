# Handlers and filters

A handler is a function that takes one argument: a context with the update and reply helpers for its chat.

```python
from zalobot import Context, Dispatcher, F, Router

dp = Dispatcher()


@dp.command("add", "a")  # "/add 50k coffee" or "/a ..." (any case)
def add(ctx: Context) -> None:
    amount, _, note = ctx.args.partition(" ")
    ctx.reply_text(f"Added {amount} for {note}")
```

## Which handler runs

The first handler whose filters all match gets the update. A dispatcher tries its own handlers in the order they
were added, then the routers added with `include()`, then its `fallback` (only the dispatcher has one).

```python
admin = Router("admin")


@admin.command("stats", filters=(F.from_user("6ede9afa66b88fe6d6a9"),))
def stats(ctx: Context) -> None: ...


dp.include(admin)


@dp.fallback
def unknown(ctx: Context) -> None:
    ctx.reply_text("Try /add 50k coffee")
```

## Filters

| Filter | Matches |
|---|---|
| `F.text`, `F.photo`, `F.sticker`, `F.voice`, `F.file`, `F.link` | the message kind |
| `F.unsupported` | a message Zalo withholds (protected accounts) |
| `F.private`, `F.group` | the chat type (`PRIVATE` or `GROUP`) |
| `F.command("a", "b")` | `/a` or `/b`; `F.command()` = any command |
| `F.regex(r"\d+k")` | text, or a photo/link caption, matching the pattern |
| `F.mentioned("Bot MyShop")` | text or caption mentioning `@Bot MyShop` (case-insensitive) |
| `F.from_user(id, ...)`, `F.chat(id, ...)` | given senders or chats |

Combine them: `F.text & F.private`, `F.photo | F.file`, `~F.command()`.

## The context

| | |
|---|---|
| `ctx.update`, `ctx.message` | the update and its message |
| `ctx.text`, `ctx.command`, `ctx.args` | the text, the command word, the text after it |
| `ctx.chat_id`, `ctx.user_id` | where it came from |
| `ctx.is_private`, `ctx.is_group` | whether the message came from a 1-to-1 chat or a group |
| `ctx.strip_mention(bot_name)` | `ctx.text` with a leading `@bot_name` group mention removed |
| `ctx.reply_text(text, parse_mode=None)` | send text or a `Text` |
| `ctx.reply_long(text)` | text over 2,000 characters, split at line breaks |
| `ctx.reply_photo(photo, caption)` | image URL or uploaded file (`Path`, `bytes`, binary file) |
| `ctx.reply_sticker(id)` | sticker |
| `ctx.reply_voice(voice_url, voice=...)` | `.aac` URL or uploaded `.aac` file (1-to-1 and groups) |
| `ctx.reply_file(file, file_url=..., file_name=..., caption=...)` | file URL or uploaded file (1-to-1 and groups) |
| `ctx.typing()` | show "typing..." |

## Group chats

To add your bot to a Zalo group:

1. Open the **Zalo Bot Creator** mini app, pick your bot and share the link under **"Mời Bot vào nhóm"**
   (*"Invite bot to group"*) into the group chat.
2. The group owner taps the link and confirms **"Thêm Bot vào Nhóm"** (*"Add bot to group"*).

Inside a group, Zalo delivers updates when a member **replies directly** to one of the bot's messages or
**`@mentions`** the bot. `ctx.message.chat.chat_type` is `"GROUP"` (`ctx.is_group` is `True`), and `ctx.chat_id` is
the group id you reply to. Because group text and link captions may start with `@BotName`, use
`ctx.strip_mention(bot_name)` (or `zalobot.strip_mention`) before parsing commands or prompts:

```python
@dp.message(F.group & F.text)
def on_group(ctx: Context) -> None:
    body = (ctx.strip_mention("Bot MyShop") or "").strip()
    ctx.reply_text(f"Heard in group: {body}")
```

`send_message`, `send_photo`, `send_sticker`, `send_voice` and `send_file` all support group chats. See
`examples/group_bot.py` for a full example.

## Errors in handlers

An exception in a handler never stops the bot. It goes to the router's `@router.error` hook, or the
dispatcher's. With no hook, it is logged on the `zalobot` logger. With an `AsyncBot`, an `async def` hook gets an
`AsyncContext` and a plain hook runs in a worker thread, as handlers do, so either kind can reply.

```python
@dp.error
def on_error(ctx: Context, exc: Exception) -> None:
    ctx.reply_text("Sorry, something went wrong.")
```

## Repeated messages

The dispatcher remembers the last 1,000 message ids (`Dispatcher(dedupe_size=...)`), so a message Zalo delivers
twice is handled once.

## Plain and async handlers

| Bot | `def` handler | `async def` handler |
|---|---|---|
| `Bot` | runs, gets `Context` | refused (TypeError) |
| `AsyncBot` | runs in a worker thread, gets `Context` | awaited, gets `AsyncContext` |
