FROM python:3.12-slim

WORKDIR /app

# Сначала зависимости (кэшируется)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Потом код
COPY . .

ENV PYTHONUNBUFFERED=1

# Токен передаётся через переменную окружения BOT_TOKEN
CMD ["python", "bot.py"]
