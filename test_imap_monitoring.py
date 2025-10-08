"""
Тест IMAP мониторинга - проверяет что новые письма видны сразу.
"""
import asyncio
import aioimaplib
from datetime import datetime

# Ваши настройки
IMAP_HOST = "imap.gmail.com"
IMAP_PORT = 993
IMAP_USER = "serviceviguard@gmail.com"
IMAP_PASSWORD = "vmtz vvyw bnop hqig"
MAILBOX = '[Gmail]/&BB4EQgQ,BEAEMAQyBDsENQQ9BD0ESwQ1-'

async def test_monitoring():
    """Тест что NOOP обновляет список писем."""
    
    print("=" * 70)
    print("ТЕСТ IMAP МОНИТОРИНГА")
    print("=" * 70)
    print()
    print("Этот скрипт будет проверять почту каждые 5 секунд.")
    print("Отправьте НОВОЕ письмо с этого аккаунта и увидите его СРАЗУ!")
    print()
    print("Ctrl+C для остановки")
    print("=" * 70)
    print()
    
    # Подключаемся
    client = aioimaplib.IMAP4_SSL(host=IMAP_HOST, port=IMAP_PORT)
    await client.wait_hello_from_server()
    
    # Авторизация
    await client.login(IMAP_USER, IMAP_PASSWORD)
    print(f"✅ Подключились к {IMAP_USER}")
    
    # Выбираем mailbox
    await client.select(MAILBOX)
    print(f"✅ Выбран mailbox: {MAILBOX}")
    print()
    
    # Первая проверка
    response = await client.uid_search("ALL")
    uid_data = response.lines[0].decode('utf-8') if response.lines else ""
    initial_uids = [int(uid) for uid in uid_data.split() if uid.isdigit()]
    print(f"📧 Сейчас в папке {len(initial_uids)} писем (UIDs: {initial_uids[-3:] if len(initial_uids) > 3 else initial_uids}...)")
    print()
    print("🔍 Начинаем мониторинг...")
    print()
    
    last_count = len(initial_uids)
    iteration = 0
    
    try:
        while True:
            iteration += 1
            current_time = datetime.now().strftime("%H:%M:%S")
            
            # ВАЖНО: NOOP обновляет состояние mailbox
            await client.noop()
            
            # Проверяем письма
            response = await client.uid_search("ALL")
            uid_data = response.lines[0].decode('utf-8') if response.lines else ""
            current_uids = [int(uid) for uid in uid_data.split() if uid.isdigit()]
            current_count = len(current_uids)
            
            # Есть ли новые?
            if current_count > last_count:
                new_uids = current_uids[last_count:]
                print(f"[{current_time}] 🆕 НАЙДЕНО НОВЫХ ПИСЕМ: {len(new_uids)} шт (UIDs: {new_uids})")
                last_count = current_count
            else:
                print(f"[{current_time}] Проверка #{iteration}: {current_count} писем (нет новых)")
            
            # Ждём 5 секунд
            await asyncio.sleep(5)
            
    except KeyboardInterrupt:
        print()
        print("⛔ Остановлено")
    finally:
        await client.logout()

if __name__ == "__main__":
    asyncio.run(test_monitoring())


