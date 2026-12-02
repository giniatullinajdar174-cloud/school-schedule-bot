"""Тесты логики расписания без Telegram: python test_logic.py"""
from datetime import datetime

import schedule_logic as sl

data = sl.load_schedule("schedule.json")

# 1) JSON читается и структура на месте
assert len(data["lesson_times"]) == 7, "должно быть 7 звонков"
assert data["days"]["mon"]["name"] == "Понедельник"

# 2) Форматирование дня
text = sl.format_day("mon", data)
assert "Разговоры о важном" in text
assert "08:00–08:40" in text
assert "Физика" in text

# 3) «Какой урок сейчас» на среде (02.12.2026 — среда)
WED = "wed"

# 08:10 — идёт 1-й урок (Геометрия, 08:00–08:40)
st = sl.lesson_state(WED, data, datetime(2026, 12, 2, 8, 10))
assert st["status"] == "lesson", st
assert st["current"]["subject"] == "Геометрия", st

# 08:45 — перемена, следующий Обществознание в 08:55
st = sl.lesson_state(WED, data, datetime(2026, 12, 2, 8, 45))
assert st["status"] == "break", st
assert st["next"]["subject"] == "Обществознание", st

# 12:40 — идёт 6-й урок (Англ. яз. 12:35–13:15)
st = sl.lesson_state(WED, data, datetime(2026, 12, 2, 12, 40))
assert st["status"] == "lesson", st
assert st["current"]["subject"] == "Англ. яз.", st

# 13:20 — уроки закончились
st = sl.lesson_state(WED, data, datetime(2026, 12, 2, 13, 20))
assert st["status"] == "over", st

# 4) Воскресенье — уроков нет
st = sl.lesson_state("sun", data, datetime(2026, 12, 6, 10, 0))
assert st["status"] == "none", st

# 5) Алиасы дней
assert sl.find_day_key("пт") == "fri"
assert sl.find_day_key("5") == "fri"
assert sl.find_day_key("Суббота") == "sat"
assert sl.find_day_key("абракадабра") is None

# 6) Текст /now
msg = sl.format_now(WED, data, datetime(2026, 12, 2, 8, 10))
assert "Геометрия" in msg and "до 08:40" in msg, msg

print("OK: все тесты логики пройдены")
