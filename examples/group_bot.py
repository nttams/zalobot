"""Handling messages in a Zalo group chat.

    ZALO_BOT_TOKEN=... uv run python examples/group_bot.py

Invite the bot to a group from the Zalo Bot Creator mini app ("Mời Bot vào nhóm"). Inside a group, Zalo delivers
messages that @mention the bot or reply directly to one of the bot's messages.
"""

import os

from zalobot import Bot, Context, Dispatcher, F

BOT_NAME = os.environ.get("ZALO_BOT_NAME", "Bot Helper")

dp = Dispatcher()


@dp.message(F.group & F.text)
def on_group_text(ctx: Context) -> None:
    cleaned = (ctx.strip_mention(BOT_NAME) or "").strip()
    if cleaned.lower().startswith("/ping"):
        ctx.reply_text(f"Pong from group {ctx.chat_id}!")
    elif cleaned:
        ctx.reply_text(f"{ctx.message.from_user.display_name} said: {cleaned}")


@dp.message(F.group & F.file)
def on_group_file(ctx: Context) -> None:
    ctx.reply_text(f"Got file {ctx.message.file_name} ({ctx.message.file_size} bytes)")


@dp.message(F.group & F.link)
def on_group_link(ctx: Context) -> None:
    ctx.reply_text(f"Got link: {ctx.message.link_url}")


if __name__ == "__main__":
    dp.run_polling(Bot(os.environ["ZALO_BOT_TOKEN"]))
