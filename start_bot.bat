@echo off
chcp 65001 >nul
cd /d "%~dp0"
title School Schedule Bot
python bot.py
echo.
echo Бот остановлен. Нажми любую клавишу, чтобы закрыть.
pause >nul
