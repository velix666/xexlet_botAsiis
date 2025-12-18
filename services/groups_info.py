# services/groups_info.py
import requests

def get_all_groups():
    """Получает список всех групп с API"""
    try:
        url = "https://schedule.mstimetables.ru/api/publications/groups"
        payload = {
            "publicationId": "cdb2a14c-a891-4f9f-b56c-7e8eb559c766"
        }
        
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            groups = response.json()
            return groups
        return []
    except:
        return []

def find_group_by_id(group_id):
    """Находит группу по ID и возвращает её название"""
    groups = get_all_groups()
    for group in groups:
        if str(group.get('id')) == str(group_id):
            return group.get('name', f'Группа {group_id}')
    return f'Группа {group_id}'  # Если не нашли, возвращаем просто номер

def search_groups_by_name(search_term):
    """Ищет группы по названию"""
    groups = get_all_groups()
    results = []
    search_term = search_term.lower()
    
    for group in groups:
        name = group.get('name', '').lower()
        if search_term in name:
            results.append(f"{group['id']} - {group['name']}")
    
    return results[:10]  # Возвращаем первые 10 результатов