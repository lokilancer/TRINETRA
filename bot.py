"""TRINETRA - Telegram controller for a restricted Windows PC folder."""
import io
import logging
import platform
import subprocess
from pathlib import Path

from PIL import ImageGrab
from telegram import Update
from telegram.request import HTTPXRequest
from telegram.constants import ChatType, ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from config import load_settings
from modules.applications import launch_application
from modules.filesystem import (
    current_directory,
    list_directory,
    change_directory,
    file_for_download,
)
from modules.monitoring import system_summary
from modules.power import perform_power_action
from modules.security import PathSecurityError, validate_path


logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger("trinetra")
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

SETTINGS = load_settings()


def authorized(update: Update) -> bool:
    user = update.effective_user
    chat = update.effective_chat
    return bool(
        user
        and chat
        and user.id == SETTINGS.authorized_user_id
        and chat.type == ChatType.PRIVATE
    )


def user_directory(update: Update, context: ContextTypes.DEFAULT_TYPE) -> Path:
    stored = context.user_data.get("current_dir", "")
    try:
        return current_directory(SETTINGS.pc_root, stored)
    except (OSError, PathSecurityError):
        context.user_data["current_dir"] = ""
        return SETTINGS.pc_root


def remember_directory(context: ContextTypes.DEFAULT_TYPE, directory: Path) -> None:
    checked = validate_path(SETTINGS.pc_root, SETTINGS.pc_root, str(directory))
    context.user_data["current_dir"] = str(checked.relative_to(SETTINGS.pc_root))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    context.user_data.setdefault("current_dir", "")
    await update.message.reply_text(
        "🕉️ **TRINETRA Remote PC Controller**\n\n"
        "Your private PC controller is online.\n"
        "Use /help to see available commands.",
        parse_mode=ParseMode.MARKDOWN,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    message = (
        "TRINETRA commands\n\n"
        "PC\n"
        "/status - bot and PC status\n"
        "/system - CPU, RAM, disk and battery\n"
        "/screenshot - capture the desktop\n\n"
        "Files\n"
        "/pwd - current folder\n"
        "/ls - list current folder\n"
        "/ls folder name - list a folder\n"
        "/cd folder name - enter a folder\n"
        "/cd .. - go to parent folder\n"
        "/get filename - download a file\n\n"
        "Applications\n"
        "/run notepad\n"
        "/run calc\n\n"
        "Power\n"
        "/shutdown - request shutdown\n"
        "/hibernate - request hibernation\n"
        "/confirm_shutdown - confirm shutdown\n"
        "/confirm_hibernate - confirm hibernation\n"
        "/cancel_power - cancel pending action\n\n"
        "File access is restricted to the configured PC_ROOT."
    )
    await update.message.reply_text(message)



async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    await update.message.reply_text(
        f"🟢 TRINETRA is running\n"
        f"Computer: {platform.node()}\n"
        f"Operating system: {platform.system()}\n"
        f"Restricted folder: `{SETTINGS.pc_root}`",
        parse_mode=ParseMode.MARKDOWN,
    )


async def system(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    try:
        await update.message.reply_text(system_summary(), parse_mode=ParseMode.MARKDOWN)
    except Exception:
        logger.exception("System monitoring failed")
        await update.message.reply_text("Could not collect system information.")


async def screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    if not SETTINGS.enable_screenshots:
        await update.message.reply_text("Screenshots are disabled in this installation.")
        return
    if platform.system() != "Windows":
        await update.message.reply_text("Screenshots are supported only on Windows.")
        return
    try:
        image = ImageGrab.grab()
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)
        await update.message.reply_photo(photo=buffer, caption="TRINETRA desktop screenshot")
    except Exception:
        logger.exception("Screenshot failed")
        await update.message.reply_text("Could not capture the desktop. Check the logged-in desktop session.")


async def pwd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    directory = user_directory(update, context)
    await update.message.reply_text(f"Current folder: {directory}")



async def ls(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    current = user_directory(update, context)
    requested = " ".join(context.args).strip()
    try:
        target = validate_path(SETTINGS.pc_root, current, requested) if requested else current
        if not target.is_dir():
            raise NotADirectoryError
        entries = list_directory(SETTINGS.pc_root, target)
        if not entries:
            await update.message.reply_text("This folder is empty.")
            return
        lines = []
        for entry in entries[:100]:
            if entry.is_dir():
                lines.append(f"📁 {entry.name}/")
            else:
                size = entry.stat().st_size
                lines.append(f"📄 {entry.name} ({size:,} bytes)")
        suffix = f"\n…and {len(entries) - 100} more entries." if len(entries) > 100 else ""
        await update.message.reply_text("\n".join(lines) + suffix)
    except (OSError, PermissionError, PathSecurityError, NotADirectoryError):
        await update.message.reply_text("Cannot list that folder or access is not permitted.")


async def cd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    requested = " ".join(context.args).strip()
    if not requested:
        await update.message.reply_text("Usage: /cd folder name")
        return
    current = user_directory(update, context)
    try:
        target = change_directory(SETTINGS.pc_root, current, requested)
        remember_directory(context, target)
        await update.message.reply_text(f"📁 Now in `{target}`", parse_mode=ParseMode.MARKDOWN)
    except FileNotFoundError:
        await update.message.reply_text("Folder not found.")
    except (OSError, PermissionError, NotADirectoryError, PathSecurityError):
        await update.message.reply_text("Cannot enter that folder or access is not permitted.")


async def get_file(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    requested = " ".join(context.args).strip()
    if not requested:
        await update.message.reply_text("Usage: /get filename")
        return

    current = user_directory(update, context)
    max_bytes = SETTINGS.max_download_mb * 1024 * 1024

    try:
        target = file_for_download(SETTINGS.pc_root, current, requested, max_bytes)
        target = validate_path(SETTINGS.pc_root, current, str(target))

        with target.open("rb") as file_handle:
            file_data = file_handle.read(max_bytes + 1)

        if len(file_data) > max_bytes:
            raise ValueError(
                f"File is too large. Maximum download size is {SETTINGS.max_download_mb} MB."
            )

        await update.message.reply_document(
            document=io.BytesIO(file_data),
            filename=target.name,
            caption=f"Downloaded from the permitted folder: {target.name}",
        )
    except FileNotFoundError:
        await update.message.reply_text("File not found.")
    except IsADirectoryError:
        await update.message.reply_text("That path is a folder. Use /ls to browse it.")
    except ValueError as exc:
        await update.message.reply_text(str(exc))
    except (OSError, PermissionError, PathSecurityError):
        await update.message.reply_text("Download failed or access is not permitted.")


async def run_app(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    if not context.args:
        await update.message.reply_text("Usage: /run notepad or /run calc")
        return
    result = launch_application(" ".join(context.args))
    await update.message.reply_text(result)


async def request_power(update: Update, context: ContextTypes.DEFAULT_TYPE, action: str) -> None:
    if not authorized(update):
        return
    if action == "shutdown" and not SETTINGS.enable_shutdown:
        await update.message.reply_text("Shutdown is disabled in this installation.")
        return
    if action == "hibernate" and not SETTINGS.enable_hibernate:
        await update.message.reply_text("Hibernate is disabled in this installation.")
        return
    context.user_data["pending_power"] = action
    await update.message.reply_text(
        f"⚠️ This will {action} the Windows laptop, not stop only the bot.\n"
        f"To proceed, send /confirm_{action}.\n"
        "To cancel, send /cancel_power."
    )


async def shutdown(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await request_power(update, context, "shutdown")


async def hibernate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await request_power(update, context, "hibernate")


async def confirm_power(update: Update, context: ContextTypes.DEFAULT_TYPE, action: str) -> None:
    if not authorized(update):
        return
    if context.user_data.get("pending_power") != action:
        await update.message.reply_text(f"No pending {action} request. Use /{action} first.")
        return
    if action == "shutdown" and not SETTINGS.enable_shutdown:
        context.user_data.pop("pending_power", None)
        await update.message.reply_text("Shutdown is disabled.")
        return
    if action == "hibernate" and not SETTINGS.enable_hibernate:
        context.user_data.pop("pending_power", None)
        await update.message.reply_text("Hibernate is disabled.")
        return
    context.user_data.pop("pending_power", None)
    try:
        await update.message.reply_text(f"Confirmed. The laptop will now {action}.")
        perform_power_action(action)
    except (OSError, RuntimeError, subprocess.SubprocessError):
        logger.exception("Power action failed")
        await update.message.reply_text(f"Could not {action} the laptop. Check Windows power settings.")


async def confirm_shutdown(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await confirm_power(update, context, "shutdown")


async def confirm_hibernate(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await confirm_power(update, context, "hibernate")


async def cancel_power(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not authorized(update):
        return
    pending = context.user_data.pop("pending_power", None)
    await update.message.reply_text(
        f"Cancelled pending {pending} request." if pending else "There is no pending power request."
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    # Avoid logging exception text/tracebacks that could contain request URLs
    # or other sensitive values.
    logger.error("Unhandled bot error (%s)", type(context.error).__name__)
    # Do not echo exception details, local paths, or secrets to Telegram.


def main() -> None:
    request = HTTPXRequest(connect_timeout=30, read_timeout=30, write_timeout=30, pool_timeout=30, connection_pool_size=8)
    updates_request = HTTPXRequest(connect_timeout=30, read_timeout=40, write_timeout=30, pool_timeout=30, connection_pool_size=8)
    application = (Application.builder().token(SETTINGS.bot_token).request(request).get_updates_request(updates_request).build())

    handlers = [
        CommandHandler("start", start),
        CommandHandler("help", help_command),
        CommandHandler("status", status),
        CommandHandler("system", system),
        CommandHandler("screenshot", screenshot),
        CommandHandler("pwd", pwd),
        CommandHandler("ls", ls),
        CommandHandler("cd", cd),
        CommandHandler("get", get_file),
        CommandHandler("run", run_app),
        CommandHandler("shutdown", shutdown),
        CommandHandler("hibernate", hibernate),
        CommandHandler("confirm_shutdown", confirm_shutdown),
        CommandHandler("confirm_hibernate", confirm_hibernate),
        CommandHandler("cancel_power", cancel_power),
    ]
    for handler in handlers:
        application.add_handler(handler)

    application.add_error_handler(error_handler)
    logger.info("TRINETRA starting. Restricted root: %s", SETTINGS.pc_root)
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
