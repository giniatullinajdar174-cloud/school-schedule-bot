"""Логика расписания — без Telegram.

Этот модуль можно тестировать отдельно (см. test_logic.py),
он не зависит от aiogram.
"""
import json
from datetime import datetime, time
from zoneinfo import ZoneInfo

# Часовой пояс школы. Сервер Bothost в Нидерландах, поэтому «сейчас»
# считаем не по серверу, а явно по Екатеринбургу (UTC+5).
TZ_NAME = "Asia/Yekaterinburg"
try:
    SCHOOL_TZ = ZoneInfo(TZ_NAME)
except Exception:  # на случай, если в системе нет базы часовых поясов
    SCHOOL_TZ = None


def now_local():
    """Текущее время по поясу школы (naive — чтобы сравнивать с '08:00')."""
    if SCHOOL_TZ is not None:
        return datetime.now(SCHOOL_TZ).replace(tzinfo=None)
    return datetime.now()

# Порядок дней: mon..sun (совпадает с datetime.weekday(): Пн=0 ... Вс=6)
WEEKDAY_KEYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]

# Как пользователь может назвать день в /day <день>
DAY_ALIASES = {
    "1": "mon", "пн": "mon", "пнд": "mon", "понедельник": "mon", "monday": "mon",
    "2": "tue", "вт": "tue", "втр": "tue", "вторник": "tue", "tuesday": "tue",
    "3": "wed", "ср": "wed", "срд": "wed", "среда": "wed", "wednesday": "wed",
    "4": "thu", "чт": "thu", "чтв": "thu", "четверг": "thu", "thursday": "thu",
    "5": "fri", "пт": "fri", "птн": "fri", "пятница": "fri", "friday": "fri",
    "6": "sat", "сб": "sat", "сбт": "sat", "суббота": "sat", "saturday": "sat",
    "7": "sun", "вс": "sun", "вск": "sun", "воскресенье": "sun", "sunday": "sun",
}

EMPTY_MARKS = {"", "—", "-", "none", "null"}


def load_schedule(path="schedule.json"):
    """Читает schedule.json и возвращает словарь."""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _to_time(value):
    """'08:00' -> datetime.time(8, 0)."""
    h, m = value.split(":")
    return time(int(h), int(m))


def today_key(now=None):
    """Ключ дня недели для даты (по умолчанию — сейчас)."""
    now = now or now_local()
    return WEEKDAY_KEYS[now.weekday()]


def find_day_key(arg):
    """Разбирает аргумент /day: '1', 'пн', 'среда' -> 'mon' и т.п. или None."""
    if not arg:
        return None
    return DAY_ALIASES.get(arg.strip().lower())


def _existing_entries(day, lesson_times):
    """Список уроков, у которых есть и предмет, и время."""
    lessons = day.get("lessons", []) or []
    entries = []
    for i, subject in enumerate(lessons):
        text = str(subject).strip()
        if text.lower() in EMPTY_MARKS:
            continue
        if i >= len(lesson_times):
            continue
        lt = lesson_times[i]
        entries.append({
            "num": i + 1,
            "subject": text,
            "start": lt["start"],
            "end": lt["end"],
        })
    return entries


def format_day(key, data):
    """Красивый текст расписания на день."""
    day = data.get("days", {}).get(key)
    if not day:
        return "Данных на этот день нет."
    title = day.get("name", key)
    entries = _existing_entries(day, data.get("lesson_times", []))
    if not entries:
        return f"📅 {title}\n\nУроков нет 🎉"
    lines = [f"📅 {title}", ""]
    for e in entries:
        lines.append(f"{e['num']}. {e['start']}–{e['end']} — {e['subject']}")
    return "\n".join(lines)


def lesson_state(key, data, now=None):
    """Что происходит в момент `now` в день `key`.

    Возвращает dict:
      {"status": "lesson", "current": {...}}
      {"status": "break",  "next": {...}}
      {"status": "over"}      - уроки закончились
      {"status": "none"}      - сегодня уроков нет
    """
    now = now or now_local()
    day = data.get("days", {}).get(key)
    if not day:
        return {"status": "none"}
    entries = _existing_entries(day, data.get("lesson_times", []))
    if not entries:
        return {"status": "none"}

    current = now.time()
    for e in entries:
        if _to_time(e["start"]) <= current <= _to_time(e["end"]):
            return {"status": "lesson", "current": e}
    for e in entries:
        if current < _to_time(e["start"]):
            return {"status": "break", "next": e}
    return {"status": "over"}


def format_now(key, data, now=None):
    """Текст для команды /now."""
    state = lesson_state(key, data, now)
    if state["status"] == "lesson":
        e = state["current"]
        return f"🔔 Сейчас {e['num']}-й урок: {e['subject']} (до {e['end']})"
    if state["status"] == "break":
        e = state["next"]
        return f"☕ Сейчас перемена. Следующий урок: {e['subject']} в {e['start']}"
    if state["status"] == "over":
        return "🎉 Уроки закончились!"
    return "Сегодня уроков нет 😌"
