import os
from dotenv import load_dotenv

print("🧪 ТЕСТ .env ФАЙЛА")
print("=" * 40)

# 1. Проверка существования файла
env_exists = os.path.exists(".env")
if env_exists:
    print("1. Файл .env существует: ✅ ДА")
else:
    print("1. Файл .env существует: ❌ НЕТ")

if env_exists:
    # 2. Чтение файла напрямую
    with open(".env", "r") as f:
        content = f.read()
    print("2. Содержимое .env:")
    print(f'   "{content}"')
    
    # 3. Проверка через dotenv
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if token:
        print("3. Токен через dotenv: ✅ ЕСТЬ")
        print(f"   Токен: {token[:10]}...")
    else:
        print("3. Токен через dotenv: ❌ НЕТ")
else:
    print("2. ❌ Создайте файл .env с содержимым:")
    print("   BOT_TOKEN=8111198657:AAGcbP1J90dB2cUbj4xhZvMkp2ceHWSJDmw")

print("=" * 40)
