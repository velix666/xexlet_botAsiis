import requests
import json
import os
from datetime import datetime, timedelta

CACHE_FILE = 'groups_cache.json'
CACHE_DURATION = 86400  # 24 часа

def load_cached_groups():
    """Загружает группы из кэша"""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                cache = json.load(f)
                
            cache_time = datetime.fromisoformat(cache.get('timestamp', '2000-01-01'))
            if datetime.now() - cache_time < timedelta(seconds=CACHE_DURATION):
                return cache.get('groups', [])
        except:
            pass
    return None

def save_groups_to_cache(groups):
    """Сохраняет группы в кэш"""
    cache = {
        'timestamp': datetime.now().isoformat(),
        'groups': groups
    }
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def get_all_groups_cached():
    """Получает группы с кэшированием"""
    cached = load_cached_groups()
    if cached is not None:
        return cached
    
    try:
        url = "https://schedule.mstimetables.ru/api/publications/groups"
        payload = {
            "publicationId": "cdb2a14c-a891-4f9f-b56c-7e8eb559c766"
        }
        
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            groups = response.json()
            simplified_groups = simplify_group_names(groups)
            save_groups_to_cache(simplified_groups)
            return simplified_groups
        return []
    except Exception as e:
        print(f'❌ Ошибка загрузки групп: {e}')
        return []

def simplify_group_names(groups):
    """Упрощает длинные названия групп"""
    simplified = []
    for group in groups:
        original_name = group.get('name', '')
        group_id = group.get('id')
        
        simple_name = simplify_name(original_name)
        
        simplified.append({
            'id': group_id,
            'original_name': original_name,
            'simple_name': simple_name,
            'full_name': f"{simple_name} ({group_id})"
        })
    
    simplified.sort(key=lambda x: x['simple_name'])
    return simplified

def simplify_name(full_name):
    """Упрощает полное название группы"""
    if not full_name:
        return "Без названия"
    
    name = full_name
    
    if "Направление подготовки:" in name:
        name = name.split("Направление подготовки:")[-1].strip()
    
    if "Профиль:" in name:
        name = name.split("Профиль:")[0].strip()
    
    words = name.split()
    if len(words) > 4:
        name = ' '.join(words[:4]) + '...'
    
    return name.strip()

def search_groups_simple(search_term):
    """Ищет группы с упрощенными названиями"""
    groups = get_all_groups_cached()
    search_term = search_term.lower()
    results = []
    
    for group in groups:
        if (search_term in group['simple_name'].lower() or 
            search_term in group['original_name'].lower() or 
            search_term in str(group['id'])):
            results.append(group)
    
    return results[:15]

def get_group_by_id(group_id):
    """Находит группу по ID"""
    groups = get_all_groups_cached()
    for group in groups:
        if str(group['id']) == str(group_id):
            return group
    return None