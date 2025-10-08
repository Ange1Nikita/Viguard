@echo off
chcp 65001 >nul
echo ========================================
echo Исправление имени папки Отправленные
echo ========================================
echo.

REM Обновляем .env из env.ready
echo Обновление .env файла...
copy /Y env.ready .env >nul

if %errorlevel% equ 0 (
    echo ✅ Конфигурация обновлена!
    echo.
    echo Установлено правильное имя папки:
    echo   [Gmail]/^&BB4EQgQ,BEAEMAQyBDsENQQ9BD0ESwQ1-
    echo.
    echo Это UTF-7 кодировка для "Отправленные"
    echo.
    echo ========================================
    echo Перезапустите бота:
    echo   python -m app.main
    echo ========================================
) else (
    echo ❌ Ошибка обновления .env
)
echo.
pause


