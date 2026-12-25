"""TRINETRA — Telegram remote PC controller."""
from __future__ import annotations
import asyncio
import io
from html import escape as _esc
from pathlib import Path

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, ContextTypes,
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


def _status_emoji(pct: float) -> str:
    if pct < 50:
        return "🟢"
    if pct < 80:
        return "🟡"
    return "🔴"


def _status_block() -> str:
    cpu = monitoring.psutil.cpu_percent(interval=0.2)
    ram = monitoring.psutil.virtual_memory().percent
    return (
        "🟢 <b>TRINETRA online</b>\n"
        f"🖥️ Host: <code>{monitoring.platform.node()}</code>\n"
        f"{_status_emoji(cpu)} CPU:  <code>{cpu:.1f}%</code>\n"
        f"{_status_emoji(ram)} RAM:  <code>{ram:.1f}%</code>"
    )


def _main_menu() -> InlineKeyboardMarkup:
    kb = [
        [InlineKeyboardButton("📊 Status", callback_data="menu_status"),
         InlineKeyboardButton("🖥️ System", callback_data="menu_system")],
        [InlineKeyboardButton("⚙️ Processes", callback_data="menu_processes"),
         InlineKeyboardButton("💾 Drives", callback_data="menu_drives")],
        [InlineKeyboardButton("📶 Wi-Fi", callback_data="menu_wifi"),
         InlineKeyboardButton("🖥️ Screenshot", callback_data="menu_screenshot")],
        [InlineKeyboardButton("📂 Files", callback_data="menu_files"),
         InlineKeyboardButton("📝 Logs", callback_data="menu_logs")],
    ]
    return InlineKeyboardMarkup(kb)


def _back_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton("⬅️ Back", callback_data="menu_back")]])


# ------------------------------------------------------------------ existing commands
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(
        "🟢 <b>TRINETRA online</b>\nTap a button below or send /help.",
        parse_mode="HTML",
        reply_markup=_main_menu(),
    )


async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(
        "📋 <b>Main Menu</b>\nTap a button below.",
        parse_mode="HTML",
        reply_markup=_main_menu(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    text = (
        "🤖 <b>TRINETRA — Commands</b>\n\n"
        "📊 <b>Monitoring</b>\n"
        "<code>/status</code>  — PC &amp; bot status\n"
        "<code>/system</code>  — full system info\n"
        "<code>/processes</code> — top processes (read-only)\n"
        "<code>/drives</code>  — drive usage\n"
        "<code>/wifi</code>    — Wi-Fi details\n\n"
        "🖥️ <b>Desktop</b>\n"
        "<code>/screenshot</code> — capture desktop\n"
        "<code>/screenshot_interval &lt;s|stop&gt;</code> — repeat capture\n\n"
        "📂 <b>Files</b>\n"
        "<code>/pwd</code> · <code>/ls [folder]</code> · <code>/cd &lt;folder|..&gt;</code> · <code>/get &lt;file&gt;</code>\n\n"
        "🧰 <b>Applications</b>\n"
        "<code>/run notepad</code> · <code>/run calc</code>\n\n"
        "⚡ <b>Power</b>\n"
        "<code>/shutdown</code> + <code>/confirm_shutdown</code>\n"
        "<code>/hibernate</code> + <code>/confirm_hibernate</code>\n"
        "<code>/cancel_power</code>\n\n"
        "🔊 <b>Hardware</b>\n"
        "<code>/volume up|down|mute|unmute|set &lt;0-100&gt;</code>\n"
        "<code>/brightness &lt;0-100&gt;</code>\n\n"
        "📝 <b>Logs &amp; startup</b>\n"
        "<code>/logs</code> · <code>/autostart [enable|disable]</code>\n\n"
        "📋 <code>/menu</code> — show the button menu"
    )
    await update.message.reply_text(text, parse_mode="HTML")


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(_status_block(), parse_mode="HTML")


async def system(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    await update.message.reply_text(monitoring.get_system_info(), parse_mode="HTML")


async def screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_SCREENSHOTS, "Screenshots"):
        return
    try:
        data = monitoring.capture_screenshot()
    except Exception as e:  # noqa: BLE001
        await update.message.reply_text(f"⚠️ Screenshot failed: {_esc(str(e))}", parse_mode="HTML")
        return
    await update.message.reply_photo(photo=io.BytesIO(data))


async def pwd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    context.user_data["cwd"] = context.user_data.get("cwd", str(config.PC_ROOT))
    await update.message.reply_text(
        f"📂 <code>{_esc(context.user_data['cwd'])}</code>", parse_mode="HTML"
    )


async def ls(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    cwd = context.user_data.get("cwd", str(config.PC_ROOT))
    target = context.args[0] if context.args else cwd
    try:
        listing = filesystem.list_dir(target)
    except filesystem.FilesystemError as e:
        await update.message.reply_text(f"⚠️ {_esc(str(e))}", parse_mode="HTML")
        return
    await update.message.reply_text(
        f"📂 <b>{_esc(target)}</b>\n\n<code>{_esc(listing)}</code>", parse_mode="HTML"
    )


async def cd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: <code>/cd &lt;folder|..&gt;</code>", parse_mode="HTML")
        return
    cwd = context.user_data.get("cwd", str(config.PC_ROOT))
    try:
        context.user_data["cwd"] = filesystem.change_dir(cwd, context.args[0])
        await update.message.reply_text(
            f"📂 <code>{_esc(context.user_data['cwd'])}</code>", parse_mode="HTML"
        )
    except filesystem.FilesystemError as e:
        await update.message.reply_text(f"⚠️ {_esc(str(e))}", parse_mode="HTML")


async def get(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: <code>/get &lt;filename&gt;</code>", parse_mode="HTML")
        return
    cwd = context.user_data.get("cwd", str(config.PC_ROOT))
    try:
        data = filesystem.read_file_bytes(str(Path(cwd) / context.args[0]))
    except filesystem.FilesystemError as e:
        await update.message.reply_text(f"⚠️ {_esc(str(e))}", parse_mode="HTML")
        return
    await update.message.reply_document(document=io.BytesIO(data), filename=context.args[0])


async def run(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: <code>/run notepad|calc</code>", parse_mode="HTML")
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
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=_back_menu())


async def drives(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_DRIVE_INFO, "Drive info"):
        return
    text = await asyncio.to_thread(monitoring.get_drive_info)
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=_back_menu())


async def wifi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_WIFI_INFO, "Wi-Fi info"):
        return
    text = await asyncio.to_thread(monitoring.get_wifi_info)
    await update.message.reply_text(text, parse_mode="HTML", reply_markup=_back_menu())


async def volume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_VOLUME_CONTROL, "Volume control"):
        return
    args = context.args or []
    if not args:
        await update.message.reply_text(
            "Usage: <code>/volume up|down|mute|unmute|set &lt;0-100&gt;</code>",
            parse_mode="HTML",
        )
        return
    action = args[0].lower()
    value = None
    if action == "set":
        if len(args) < 2 or not args[1].isdigit():
            await update.message.reply_text("Usage: <code>/volume set &lt;0-100&gt;</code>", parse_mode="HTML")
            return
        value = int(args[1])
    await update.message.reply_text(audio.handle_volume(action, value))


async def brightness(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_BRIGHTNESS_CONTROL, "Brightness control"):
        return
    args = context.args or []
    if not args or not args[0].isdigit():
        await update.message.reply_text("Usage: <code>/brightness &lt;0-100&gt;</code>", parse_mode="HTML")
        return
    await update.message.reply_text(display.handle_brightness(int(args[0])))


async def logs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await _deny_if_disabled(update, config.ENABLE_ACTIVITY_LOG, "Activity log"):
        return
    await update.message.reply_text(activity_log.tail(50), parse_mode="HTML", reply_markup=_back_menu())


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
        await update.message.reply_text("Usage: <code>/autostart [enable|disable]</code>", parse_mode="HTML")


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
            f"Usage: <code>/screenshot_interval &lt;seconds|stop&gt;</code>\n"
            f"Current default: <code>{config.SCREENSHOT_INTERVAL_SECONDS}s</code>",
            parse_mode="HTML",
        )
        return
    chat_id = update.effective_chat.id
    if args[0].lower() == "stop":
        job = _screenshot_jobs.pop(chat_id, None)
        if job:
            job.schedule_removal()
            await update.message.reply_text("🛑 Scheduled screenshots stopped.")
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
        f"📸 Scheduled screenshots every <code>{seconds}s</code>. "
        f"Use <code>/screenshot_interval stop</code> to cancel.",
        parse_mode="HTML",
    )


# ------------------------------------------------------------------ menu callback
async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if not security.is_authorized(update) or not security.is_private_chat(update):
        return
    try:
        await q.answer()
    except Exception:
        pass  # callback query expired — harmless, continue handling
    data = q.data or ""

    if data == "menu_back":
        await q.message.reply_text(
            "📋 <b>Main Menu</b>\nTap a button below.",
            parse_mode="HTML",
            reply_markup=_main_menu(),
        )
        return

    if data == "menu_status":
        await q.message.reply_text(_status_block(), parse_mode="HTML", reply_markup=_back_menu())
    elif data == "menu_system":
        await q.message.reply_text(monitoring.get_system_info(), parse_mode="HTML", reply_markup=_back_menu())
    elif data == "menu_processes":
        if not config.ENABLE_PROCESS_MONITOR:
            await q.message.reply_text("Process monitor is disabled in configuration.")
            return
        text = await asyncio.to_thread(monitoring.get_top_processes, config.PROCESS_LIST_LIMIT)
        await q.message.reply_text(text, parse_mode="HTML", reply_markup=_back_menu())
    elif data == "menu_drives":
        if not config.ENABLE_DRIVE_INFO:
            await q.message.reply_text("Drive info is disabled in configuration.")
            return
        text = await asyncio.to_thread(monitoring.get_drive_info)
        await q.message.reply_text(text, parse_mode="HTML", reply_markup=_back_menu())
    elif data == "menu_wifi":
        if not config.ENABLE_WIFI_INFO:
            await q.message.reply_text("Wi-Fi info is disabled in configuration.")
            return
        text = await asyncio.to_thread(monitoring.get_wifi_info)
        await q.message.reply_text(text, parse_mode="HTML", reply_markup=_back_menu())
    elif data == "menu_screenshot":
        if not config.ENABLE_SCREENSHOTS:
            await q.message.reply_text("Screenshots are disabled in configuration.")
            return
        try:
            data_bytes = monitoring.capture_screenshot()
        except Exception as e:
            await q.message.reply_text(f"⚠️ Screenshot failed: {_esc(str(e))}", parse_mode="HTML")
            return
        await q.message.reply_photo(photo=io.BytesIO(data_bytes), reply_markup=_back_menu())
    elif data == "menu_files":
        cwd = context.user_data.get("cwd", str(config.PC_ROOT))
        try:
            listing = filesystem.list_dir(cwd)
        except filesystem.FilesystemError as e:
            await q.message.reply_text(f"⚠️ {_esc(str(e))}", parse_mode="HTML", reply_markup=_back_menu())
            return
        await q.message.reply_text(
            f"📂 <b>{_esc(cwd)}</b>\n\n<code>{_esc(listing)}</code>",
            parse_mode="HTML",
            reply_markup=_back_menu(),
        )
    elif data == "menu_logs":
        if not config.ENABLE_ACTIVITY_LOG:
            await q.message.reply_text("Activity logging is disabled in configuration.")
            return
        await q.message.reply_text(activity_log.tail(50), parse_mode="HTML", reply_markup=_back_menu())


# ------------------------------------------------------------------ main
def main():
    if not config.BOT_TOKEN or not config.AUTHORIZED_USER_ID:
        raise SystemExit("Set BOT_TOKEN and AUTHORIZED_USER_ID in .env")
    config.PC_ROOT.mkdir(parents=True, exist_ok=True)

    app = Application.builder().token(config.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_cmd))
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

    # inline keyboard
    app.add_handler(CallbackQueryHandler(menu_callback))

    print("TRINETRA running…")
    app.run_polling()


if __name__ == "__main__":
    main()
