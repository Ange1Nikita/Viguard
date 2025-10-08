"""
Проверка настройки SAFE_MODE.
"""
from app.settings import settings

print("=" * 60)
print("ПРОВЕРКА РЕЖИМА УДАЛЕНИЯ ПИСЕМ")
print("=" * 60)
print()
print(f"SAFE_MODE: {settings.safe_mode}")
print()

if settings.safe_mode:
    print("❌ Режим: БЕЗОПАСНЫЙ")
    print("   Письма НЕ удаляются после отправки в Telegram")
    print("   Остаются в Gmail")
    print()
    print("Чтобы ВКЛЮЧИТЬ удаление:")
    print("  1. Откройте .env")
    print("  2. Измените SAFE_MODE=false")
    print("  3. Перезапустите бота")
else:
    print("✅ Режим: PRODUCTION")
    print("   Письма УДАЛЯЮТСЯ после отправки в Telegram")
    print()
    print("Порядок:")
    print("  1. Письмо получено из Gmail")
    print("  2. Распарсено (текст + вложения)")
    print("  3. Отправлено в Telegram")
    print("  4. Сохранено в БД (идемпотентность)")
    print("  5. ✅ УДАЛЕНО из Gmail навсегда")
    print()
    print("⚠️ Внимание:")
    print("  - Удаление необратимо!")
    print("  - При ошибке отправки письмо НЕ удаляется")

print()
print("=" * 60)


