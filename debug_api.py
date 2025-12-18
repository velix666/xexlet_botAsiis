# debug_api.py
import requests
import json

def test_api():
    url = "https://schedule.mstimetables.ru/api/publications/group/lessons"
    
    payload = {
        "groupId": "115",
        "date": "2025-12-18",
        "publicationId": "cdb2a14c-a891-4f9f-b56c-7e8eb559c766"
    }
    
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "TestBot/1.0"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"✅ Статус: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            
            # Сохраняем полный ответ для анализа
            with open('api_debug.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            print("💾 Ответ сохранён в api_debug.json")
            
            # Показываем структуру
            print("\n📊 Структура ответа:")
            if isinstance(data, list):
                print(f"• Это список из {len(data)} элементов")
                if data:
                    print(f"• Первый элемент: {data[0]}")
            elif isinstance(data, dict):
                print(f"• Это словарь с ключами: {list(data.keys())}")
                if 'lessons' in data:
                    print(f"• Ключ 'lessons': {data['lessons'][:2] if data['lessons'] else 'пусто'}")
            
        else:
            print(f"❌ Ошибка: {response.text}")
            
    except Exception as e:
        print(f"💥 Ошибка: {e}")

if __name__ == "__main__":
    test_api()