"""
Тест Telegram подключения и получение Chat ID.
"""
import asyncio
from aiogram import Bot
from app.settings import settings


async def test_telegram():
    """Протестировать Telegram соединение."""
    bot = Bot(token=settings.telegram_bot_token)
    
    print("=" * 60)
    print("ТЕСТ TELEGRAM БОТА")
    print("=" * 60)
    print(f"Bot Token: {settings.telegram_bot_token[:20]}...")
    print(f"Chat ID: {settings.telegram_chat_id}")
    print("=" * 60)
    
    try:
        # Получаем информацию о боте
        bot_info = await bot.get_me()
        print(f"\n✅ Бот найден: @{bot_info.username}")
        print(f"   ID: {bot_info.id}")
        print(f"   Имя: {bot_info.first_name}")
        
        # Пробуем отправить сообщение
        print(f"\n📤 Пытаемся отправить сообщение в чат {settings.telegram_chat_id}...")
        
        message = await bot.send_message(
            chat_id=settings.telegram_chat_id,
            text="✅ Тест подключения успешен!\n\nБот работает правильно."
        )
        
        print(f"✅ Сообщение отправлено успешно!")
        print(f"   Message ID: {message.message_id}")
        print(f"   Chat ID: {message.chat.id}")
        print(f"   Chat Type: {message.chat.type}")
        
        if message.chat.type == "private":
            print(f"   User: {message.chat.first_name}")
        elif message.chat.type in ["group", "supergroup"]:
            print(f"   Group: {message.chat.title}")
        elif message.chat.type == "channel":
            print(f"   Channel: {message.chat.title}")
        
        print("\n" + "=" * 60)
        print("🎉 ВСЁ РАБОТАЕТ!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        print("\n" + "=" * 60)
        print("ВОЗМОЖНЫЕ ПРИЧИНЫ:")
        print("=" * 60)
        print("1. Вы не написали боту /start")
        print("2. Chat ID неправильный")
        print("3. Если группа/канал - бот не добавлен")
        print("\n" + "=" * 60)
        print("ЧТО ДЕЛАТЬ:")
        print("=" * 60)
        print(f"1. Найдите бота: @{bot_info.username if 'bot_info' in locals() else 'unknown'}")
        print("2. Напишите боту: /start")
        print("3. Получите Chat ID через @userinfobot")
        print("4. Обновите .env файл")
        print("=" * 60)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(test_telegram())

