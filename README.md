# 📅 Бот расписания уроков

Telegram-бот, который показывает расписание по дням и подсказывает,
какой урок идёт сейчас и что будет дальше.

## Что умеет

| Команда | Что делает |
|---|---|
| `/today` | расписание на сегодня |
| `/tomorrow` | расписание на завтра |
| `/week` | вся неделя целиком |
| `/day <день>` | расписание на день: `/day 1` … `/day 7`, `/day пн`, `/day среда`, `/day сегодня`, `/day завтра` |
| `/now` | какой урок сейчас / перемена / закончились |
| `/bell` | время звонков |
| `/start`, `/help` | справка |

## Установка (по шагам)

### 1. Python
Проверь, что установлен Python 3.10+:
```
python --version
```
Если нет — скачай с https://www.python.org/downloads/ (при установке отметь «Add Python to PATH»).

### 2. Библиотека aiogram
```
pip install aiogram
```

### 3. Токен бота
1. Открой Telegram, найди **@BotFather**.
2. Отправь `/newbot`, придумай имя и username.
3. Скопируй токен вида `123456789:AAE...`.

### 4. Куда вставить токен
Открой `bot.py`, найди строку:
```python
TOKEN = os.environ.get("BOT_TOKEN", "ВСТАВЬ_СЮДА_ТОКЕН_ОТ_BOTFATHER")
```
Замени `ВСТАВЬ_СЮДА_ТОКЕН_ОТ_BOTFATHER` на свой токен:
```python
TOKEN = os.environ.get("BOT_TOKEN", "123456789:AAE...")
```
Или задай переменную окружения `BOT_TOKEN` (тогда файл трогать не нужно).

### 5. Редактирование расписания — `schedule.json`
Ничего в коде менять не нужно, всё в `schedule.json`:

```json
{
  "lesson_times": [
    { "num": 1, "start": "08:00", "end": "08:40" }
  ],
  "days": {
    "mon": { "name": "Понедельник", "lessons": ["Разговоры о важном", "География"] }
  }
}
```

- **`lesson_times`** — время звонков (номер, начало, конец).
- **`days`** — предметы по дням. Урок №N берёт время из `lesson_times[N-1]`,
  т.е. первый предмет в списке — это 1-й урок.
- Дни: `mon, tue, wed, thu, fri, sat, sun`.
- Пустой день — просто `"lessons": []`.
- Пропустить урок — поставь `""` или `"—"` вместо предмета.
- `(КР)` в названии — это контрольная работа (можно убрать/добавить).

### 6. Запуск
```
python bot.py
```
Остановить — `Ctrl+C`.

## Автозапуск (по желанию)
- **Windows:** Планировщик заданий → «Создать задачу» → триггер «При входе в систему» →
  действие «Запустить программу»: `python.exe` с аргументом `bot.py`.
- Либо просто держи окно открытым, пока пользуешься.

## Как добавить бота в Telegram (это не хостинг)

Как только бот создан через @BotFather — он уже в Telegram:
1. Найди его по `@username`, который указал в BotFather.
2. Нажми **Start** — бот ответит приветствием.
3. Друзьям дай ссылку `t.me/твой_бот`.

«Добавлять» код никуда не надо. Хостинг нужен только чтобы бот работал 24/7.

## Хостинг (чтобы работал 24/7)

Токен на сервере задавай **через переменную окружения** `BOT_TOKEN`,
а не вписывай в `bot.py` (так безопаснее).

### Вариант А. VPS + Docker (надёжно, ~150–250 ₽/мес)
```bash
# на сервере (Ubuntu), после установки Docker:
git clone <твой_репозиторий>  # или закинь папку по scp
cd school-schedule-bot
docker build -t school-bot .
docker run -d --restart=always -e BOT_TOKEN=123456:AAE... --name school-bot school-bot
```
Проверить логи: `docker logs -f school-bot`.

### Вариант Б. Railway (быстро, бесплатный триал)
1. Зарегистрируйся на https://railway.app
2. `New Project` → `Deploy from GitHub repo` (залей проект в GitHub).
3. В **Variables** добавь `BOT_TOKEN = твой токен`.
4. Railway сам увидит `Dockerfile`/`Procfile` и запустит воркер.

### Вариант В. Свой ПК (0 ₽, но только пока комп включён)
Просто `python bot.py` и не закрывай окно. Автозапуск — раздел выше.

### Вариант Г. Oracle Cloud Always Free (бесплатно навсегда)
1. Регистрация на https://oracle.com/cloud/free/ (нужна карта для верификации, списаний нет).
2. Создай Compute Instance: образ **Ubuntu 24.04**, форма **VM.Standard.A1.Flex** (ARM, Always Free).
3. Зайди по SSH и выполни:
```bash
sudo apt update && sudo apt install -y python3-pip python3-venv git
git clone <твой_репозиторий> school-schedule-bot   # или scp папку
cd school-schedule-bot
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```
4. Создай сервис systemd `/etc/systemd/system/school-bot.service`:
```ini
[Unit]
Description=School Schedule Bot
After=network.target

[Service]
WorkingDirectory=/home/ubuntu/school-schedule-bot
Environment=BOT_TOKEN=123456:AAE...
ExecStart=/home/ubuntu/school-schedule-bot/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```
5. Запусти: `sudo systemctl enable --now school-bot` и проверь `systemctl status school-bot`.

## Тесты логики (без Telegram)
```
python test_logic.py
```
Должно вывести: `OK: все тесты логики пройдены`.
