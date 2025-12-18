from services.schedule_api import get_schedule_from_api

print('🧪 Тестируем API напрямую...')
result = get_schedule_from_api()
print(f'Результат: {result}')
