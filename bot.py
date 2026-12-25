"""TRINETRA — Telegram remote PC controller."""
from __future__ import annotations
import asyncio
import io
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, ContextTypes,
)

import config
from modules import (
    monitoring, filesystem, applications, power,
    security, audio, display, activity_log, autostart,
)


# ------------------------------------------------------------------ helpers
async def _gate(update: Update, feature_on: bool, feature_name: str) -> bool:
    """Auth + private chat + feature flag. Returns True if allowed."""
    if not security.is_authorized(update):
        return False
    if not security.is_private_chat(update):
        return False
    if not feature_on:
        return False
    activity_log.record(update.effective_user.id, update.message.text or "")
    return True


async def _deny_if_disabled(update: Update, feature_on: bool, feature_name: str) -> bool:
    if not await _gate(update, feature_on, feature_name):
        if update.effective_chat and update.effective_chat.type == "private" and security.is_authorized(update) and not feature_on:
            await update.message.reply_text(f"{feature_name} is disabled in configuration.")
        return False
    return True


# ------------------------------------------------------------------ existing commands
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text("TRINETRA online. Use /help.")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(
        "/status /system /screenshot\n"
        "/pwd /ls [folder] /cd <folder|..> /get <file>\n"
        "/run notepad|calc\n"
        "/shutdown /confirm_shutdown /hibernate /confirm_hibernate /cancel_power\n"
        "/processes /drives /wifi\n"
        "/volume up|down|mute|unmute|set <0-100>\n"
        "/brightness <0-100>\n"
        "/logs\n"
        "/autostart [enable|disable]\n"
        "/screenshot_interval <seconds|stop>"
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(monitoring.get_status())


async def system(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(monitoring.get_system_info())


async def screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_SCREENSHOTS, "Screenshots"):
        return
    try:
        data = monitoring.capture_screenshot()
    except Exception as e:  # noqa: BLE001
        await update.message.reply_text(f"Screenshot failed: {e}")
        return
    await update.message.reply_photo(photo=io.BytesIO(data))


async def pwd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    context.user_data["cwd"] = context.user_data.get("cwd", str(config.PC_ROOT))
    await update.message.reply_text(context.user_data["cwd"])


async def ls(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    cwd = context.user_data.get("cwd", str(config.PC_ROOT))
    target = context.args[0] if context.args else cwd
    try:
        await update.message.reply_text(filesystem.list_dir(target))
    except filesystem.FilesystemError as e:
        await update.message.reply_text(str(e))


async def cd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /cd <folder|..>")
        return
    cwd = context.user_data.get("cwd", str(config.PC_ROOT))
    try:
        context.user_data["cwd"] = filesystem.change_dir(cwd, context.args[0])
        await update.message.reply_text(context.user_data["cwd"])
    except filesystem.FilesystemError as e:
        await update.message.reply_text(str(e))


async def get(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /get <filename>")
        return
    cwd = context.user_data.get("cwd", str(config.PC_ROOT))
    try:
        data = filesystem.read_file_bytes(str(Path(cwd) / context.args[0]))
    except filesystem.FilesystemError as e:
        await update.message.reply_text(str(e))
        return
    await update.message.reply_document(document=io.BytesIO(data), filename=context.args[0])


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /run notepad|calc")
        return
    await update.message.reply_text(applications.launch(context.args[0]))


async def shutdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_SHUTDOWN, "Shutdown"):
        return
    await update.message.reply_text(power.request_action(update.effective_user.id, "shutdown"))


async def confirm_shutdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_SHUTDOWN, "Shutdown"):
        return
    await update.message.reply_text(power.confirm_action(update.effective_user.id, "shutdown"))


async def hibernate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_HIBERNATE, "Hibernate"):
        return
    await update.message.reply_text(power.request_action(update.effective_user.id, "hibernate"))


async def confirm_hibernate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_HIBERNATE, "Hibernate"):
        return
    await update.message.reply_text(power.confirm_action(update.effective_user.id, "hibernate"))


async def cancel_power(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(power.cancel(update.effective_user.id))


# ------------------------------------------------------------------ new commands
async def processes(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_PROCESS_MONITOR, "Process monitor"):
        return
    text = await asyncio.to_thread(monitoring.get_top_processes, config.PROCESS_LIST_LIMIT)
    await update.message.reply_text(text, parse_mode="Markdown")


async def drives(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_DRIVE_INFO, "Drive info"):
        return
    text = await asyncio.to_thread(monitoring.get_drive_info)
    await update.message.reply_text(text, parse_mode="Markdown")


async def wifi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_WIFI_INFO, "Wi-Fi info"):
        return
    text = await asyncio.to_thread(monitoring.get_wifi_info)
    await update.message.reply_text(text, parse_mode="Markdown")


async def volume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_VOLUME_CONTROL, "Volume control"):
        return
    args = context.args or []
    if not args:
        await update.message.reply_text("Usage: /volume up|down|mute|unmute|set <0-100>")
        return
    action = args[0].lower()
    value = None
    if action == "set":
        if len(args) < 2 or not args[1].isdigit():
            await update.message.reply_text("Usage: /volume set <0-100>")
            return
        value = int(args[1])
    await update.message.reply_text(audio.handle_volume(action, value))


async def brightness(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_BRIGHTNESS_CONTROL, "Brightness control"):
        return
    args = context.args or []
    if not args or not args[0].isdigit():
        await update.message.reply_text("Usage: /brightness <0-100>")
        return
    await update.message.reply_text(display.handle_brightness(int(args[0])))


async def logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_ACTIVITY_LOG, "Activity log"):
        return
    await update.message.reply_text(activity_log.tail(50), parse_mode="Markdown")


async def autostart_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_AUTO_START, "Auto-start"):
        return
    args = context.args or []
    if not args:
        await update.message.reply_text(autostart.status())
        return
    action = args[0].lower()
    project_dir = Path(__file__).resolve().parent
    if action == "enable":
        await update.message.reply_text(autostart.enable(project_dir))
    elif action == "disable":
        await update.message.reply_text(autostart.disable())
    else:
        await update.message.reply_text("Usage: /autostart [enable|disable]")


_screenshot_jobs: dict[int, object] = {}


async def _send_screenshot(ctx, chat_id: int):
    try:
        data = monitoring.capture_screenshot()
        await ctx.bot.send_photo(chat_id=chat_id, photo=io.BytesIO(data))
    except Exception:  # noqa: BLE001
        pass


async def screenshot_interval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_SCREENSHOTS, "Screenshots"):
        return
    args = context.args or []
    if not args:
        await update.message.reply_text(
            f"Usage: /screenshot_interval <seconds|stop>\n"
            f"Current default: {config.SCREENSHOT_INTERVAL_SECONDS}s"
        )
        return
    chat_id = update.effective_chat.id
    if args[0].lower() == "stop":
        job = _screenshot_jobs.pop(chat_id, None)
        if job:
            job.schedule_removal()
            await update.message.reply_text("Scheduled screenshots stopped.")
        else:
            await update.message.reply_text("No scheduled screenshots running.")
        return
    if not args[0].isdigit():
        await update.message.reply_text("Interval must be a number of seconds.")
        return
    seconds = max(10, int(args[0]))

    async def _job(ctx):
        await _send_screenshot(ctx, chat_id)

    job = context.job_queue.run_repeating(_job, interval=seconds, first=seconds, name=f"shot_{chat_id}")
    _screenshot_jobs[chat_id] = job
    await update.message.reply_text(
        f"Scheduled screenshots every {seconds}s. Use /screenshot_interval stop to cancel."
    )


# ------------------------------------------------------------------ main
def main():
    if not config.BOT_TOKEN or not config.AUTHORIZED_USER_ID:
        raise SystemExit("Set BOT_TOKEN and AUTHORIZED_USER_ID in .env")
    config.PC_ROOT.mkdir(parents=True, exist_ok=True)

    app = Application.builder().token(config.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("system", system))
    app.add_handler(CommandHandler("screenshot", screenshot))
    app.add_handler(CommandHandler("pwd", pwd))
    app.add_handler(CommandHandler("ls", ls))
    app.add_handler(CommandHandler("cd", cd))
    app.add_handler(CommandHandler("get", get))
    app.add_handler(CommandHandler("run", run))
    app.add_handler(CommandHandler("shutdown", shutdown))
    app.add_handler(CommandHandler("confirm_shutdown", confirm_shutdown))
    app.add_handler(CommandHandler("hibernate", hibernate))
    app.add_handler(CommandHandler("confirm_hibernate", confirm_hibernate))
    app.add_handler(CommandHandler("cancel_power", cancel_power))

    # new
    app.add_handler(CommandHandler("processes", processes))
    app.add_handler(CommandHandler("drives", drives))
    app.add_handler(CommandHandler("wifi", wifi))
    app.add_handler(CommandHandler("volume", volume))
    app.add_handler(CommandHandler("brightness", brightness))
    app.add_handler(CommandHandler("logs", logs))
    app.add_handler(CommandHandler("autostart", autostart_cmd))
    app.add_handler(CommandHandler("screenshot_interval", screenshot_interval))

    print("TRINETRA running…")
    app.run_polling()


if __name__ == "__main__":
    main()
