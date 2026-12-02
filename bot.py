"""Telegram-бот «Расписание уроков» на aiogram 3.x.

Запуск:  python bot.py
Токен:   вписать ниже в TOKEN или задать переменную окружения BOT_TOKEN.
"""
import asyncio
import logging
import os
import sys
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.exceptions import TelegramBadRequest

import schedule_logic as sl

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# На Bothost данные для сохранения живут в /app/data; локально — рядом с ботом.
LOG_DIR = "/app/data" if os.path.isdir("/app/data") else BASE_DIR

# Логи: всегда в файл (работает и в pythonw без консоли),
# плюс в stdout, если консоль/облако есть — Bothost читает именно stdout.
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
_log_handlers = [logging.FileHandler(os.path.join(LOG_DIR, "bot.log"), encoding="utf-8")]
if sys.stdout is not None:
    _log_handlers.append(logging.StreamHandler(sys.stdout))

logging.basicConfig(level=logging.INFO, format=LOG_FORMAT, handlers=_log_handlers, force=True)
logger = logging.getLogger("school-bot")


def _load_token():
    """Токен: 1) переменная BOT_TOKEN, 2) файл token.txt, 3) заглушка."""
    token = os.environ.get("BOT_TOKEN")
    if token:
        return token.strip()
    token_file = os.path.join(BASE_DIR, "token.txt")
    if os.path.exists(token_file):
        with open(token_file, encoding="utf-8") as f:
            return f.read().strip()
    return "ВСТАВЬ_СЮДА_ТОКЕН_ОТ_BOTFATHER"


TOKEN = _load_token()

DATA = sl.load_schedule(os.path.join(BASE_DIR, "schedule.json"))

HELP = (
    "Команды:\n"
    "/today — расписание на сегодня\n"
    "/tomorrow — расписание на завтра\n"
    "/week — вся неделя\n"
    "/day <день> — расписание на выбранный день (1–7 или пн/вт/…)\n"
    "/now — какой урок сейчас и что дальше\n"
    "/bell — звонки (время уроков)\n"
    "/help — эта справка"
)


def main_menu() -> InlineKeyboardMarkup:
    """Кликабельные кнопки под сообщением."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📅 Сегодня", callback_data="today"),
         InlineKeyboardButton(text="➡️ Завтра", callback_data="tomorrow")],
        [InlineKeyboardButton(text="⏱ Сейчас", callback_data="now"),
         InlineKeyboardButton(text="📆 Вся неделя", callback_data="week")],
        [InlineKeyboardButton(text="🔔 Звонки", callback_data="bell")],
        [InlineKeyboardButton(text="Пн", callback_data="day:mon"),
         InlineKeyboardButton(text="Вт", callback_data="day:tue"),
         InlineKeyboardButton(text="Ср", callback_data="day:wed"),
         InlineKeyboardButton(text="Чт", callback_data="day:thu")],
        [InlineKeyboardButton(text="Пт", callback_data="day:fri"),
         InlineKeyboardButton(text="Сб", callback_data="day:sat"),
         InlineKeyboardButton(text="Вс", callback_data="day:sun")],
    ])


async def _show(callback: CallbackQuery, text: str):
    """Обновляет сообщение с кнопками; если текст тот же — не падает."""
    try:
        await callback.message.edit_text(text, reply_markup=main_menu())
    except TelegramBadRequest as exc:
        if "message is not modified" not in str(exc):
            await callback.message.answer(text, reply_markup=main_menu())
    await callback.answer()


dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Привет! Я бот с расписанием уроков 📅\n\nВыбери, что показать:",
        reply_markup=main_menu(),
    )


@dp.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(HELP)


@dp.message(Command("today"))
async def cmd_today(message: Message):
    await message.answer(sl.format_day(sl.today_key(), DATA))


@dp.message(Command("tomorrow"))
async def cmd_tomorrow(message: Message):
    tomorrow = datetime.now() + timedelta(days=1)
    await message.answer(sl.format_day(sl.today_key(tomorrow), DATA))


@dp.message(Command("week"))
async def cmd_week(message: Message):
    parts = [sl.format_day(key, DATA) for key in sl.WEEKDAY_KEYS]
    await message.answer("\n\n".join(parts))


@dp.message(Command("now"))
async def cmd_now(message: Message):
    await message.answer(sl.format_now(sl.today_key(), DATA))


@dp.message(Command("bell"))
async def cmd_bell(message: Message):
    lines = ["🔔 Звонки:", ""]
    for lt in DATA.get("lesson_times", []):
        lines.append(f"{lt['num']}. {lt['start']}–{lt['end']}")
    await message.answer("\n".join(lines))


@dp.message(Command("day"))
async def cmd_day(message: Message, command: CommandObject):
    arg = (command.args or "").strip().lower()
    if not arg:
        await message.answer(
            "Выбери день: /day 1 (пн) … /day 7 (вс)\n"
            "Или: /day пн, /day среда, /day сегодня, /day завтра"
        )
        return

    if arg in ("сегодня", "today"):
        key = sl.today_key()
    elif arg in ("завтра", "tomorrow"):
        key = sl.today_key(datetime.now() + timedelta(days=1))
    else:
        key = sl.find_day_key(arg)

    if not key:
        await message.answer(f"Не понял день «{arg}». Попробуй: /day 1 … /day 7 или /day пн.")
        return

    await message.answer(sl.format_day(key, DATA))


@dp.callback_query(F.data == "today")
async def cb_today(callback: CallbackQuery):
    await _show(callback, sl.format_day(sl.today_key(), DATA))


@dp.callback_query(F.data == "tomorrow")
async def cb_tomorrow(callback: CallbackQuery):
    tomorrow = datetime.now() + timedelta(days=1)
    await _show(callback, sl.format_day(sl.today_key(tomorrow), DATA))


@dp.callback_query(F.data == "week")
async def cb_week(callback: CallbackQuery):
    text = "\n\n".join(sl.format_day(key, DATA) for key in sl.WEEKDAY_KEYS)
    await _show(callback, text)


@dp.callback_query(F.data == "bell")
async def cb_bell(callback: CallbackQuery):
    lines = ["🔔 Звонки:", ""]
    for lt in DATA.get("lesson_times", []):
        lines.append(f"{lt['num']}. {lt['start']}–{lt['end']}")
    await _show(callback, "\n".join(lines))


@dp.callback_query(F.data == "now")
async def cb_now(callback: CallbackQuery):
    await _show(callback, sl.format_now(sl.today_key(), DATA))


@dp.callback_query(F.data.startswith("day:"))
async def cb_day(callback: CallbackQuery):
    key = callback.data.split(":", 1)[1]
    await _show(callback, sl.format_day(key, DATA))


async def main():
    if "ВСТАВЬ" in TOKEN:
        logger.error("Токен не задан: вставь его в token.txt или BOT_TOKEN.")
        return
    try:
        bot = Bot(TOKEN)
    except Exception as exc:
        logger.error("Похоже, токен неверный: %s", exc)
        return
    logger.info("Бот запущен. Остановить: Ctrl+C")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
