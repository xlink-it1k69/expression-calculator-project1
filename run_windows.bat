@echo off
chcp 65001 > nul
python main.py
if errorlevel 1 (
    echo.
    echo Khong the khoi dong. Hay kiem tra Python va cai dat requirements.txt.
    pause
)
