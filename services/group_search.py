# services/group_search.py
import re
from services.groups_cache import get_all_groups_cached

def parse_group_name(full_name):
    """Парсит название группы на части"""
    if not full_name:
        return {}
    
    result = {
        'full': full_name,
        'simple': full_name,
        'year': None,
        'direction': None,
        'type': None,
        'number': None,
        'specialization': None
    }
    
    # Удаляем всё после запятой (объединенные группы)
    main_part = full_name.split(',')[0].strip()
    
    # Парсим по точкам: 01-23.ИСИП.ОД.9
    parts = main_part.split('.')
    
    if len(parts) >= 3:
        # Год: 01-23 → 2023
        year_part = parts[0]
        if '-' in year_part:
            year = year_part.split('-')[1]
            result['year'] = f"20{year}" if len(year) == 2 else year
        
        # Направление: ИСИП
        if len(parts) > 1:
            result['direction'] = parts[1]
        
        # Тип обучения: ОД (очное), ОФ, ЗД и т.д.
        if len(parts) > 2:
            result['type'] = parts[2]
        
        # Номер группы: 9, 11
        if len(parts) > 3:
            # Ищем числа в последней части
            numbers = re.findall(r'\d+', parts[3])
            if numbers:
                result['number'] = numbers[0]
            
            # Ищем специализацию (РНД, ХК.Д и т.д.)
            text_parts = re.findall(r'[А-ЯЁ]+', parts[3])
            if text_parts:
                result['specialization'] = '.'.join(text_parts)
    
    # Создаем простое название
    simple_parts = []
    if result['direction']:
        simple_parts.append(result['direction'])
    if result['number']:
        simple_parts.append(f"гр.{result['number']}")
    if result['year']:
        simple_parts.append(f"({result['year']})")
    
    result['simple'] = ' '.join(simple_parts) if simple_parts else main_part
    
    return result

def search_groups_smart(search_term, limit=20):
    """Умный поиск групп"""
    all_groups = get_all_groups_cached()
    search_term = search_term.lower().strip()
    
    if not search_term:
        return []
    
    results = []
    
    for group in all_groups:
        group_id = group['id']
        original_name = group['original_name']
        parsed = parse_group_name(original_name)
        
        score = 0
        match_reasons = []
        
        # 1. Поиск по ID группы (точное совпадение)
        if search_term == str(group_id):
            score += 100
            match_reasons.append("ID группы")
        
        # 2. Поиск по направлению (ИСИП, ПИ и т.д.)
        if parsed['direction'] and search_term in parsed['direction'].lower():
            score += 50
            match_reasons.append("Направление")
        
        # 3. Поиск по номеру группы
        if parsed['number'] and search_term == parsed['number']:
            score += 40
            match_reasons.append("Номер группы")
        elif parsed['number'] and search_term in parsed['number']:
            score += 30
            match_reasons.append("Часть номера")
        
        # 4. Поиск по году
        if parsed['year'] and search_term in parsed['year']:
            score += 20
            match_reasons.append("Год набора")
        
        # 5. Поиск по полному названию
        if search_term in original_name.lower():
            score += 10
            match_reasons.append("Полное название")
        
        # 6. Поиск по типу обучения
        if parsed['type'] and search_term in parsed['type'].lower():
            score += 15
            match_reasons.append("Тип обучения")
        
        if score > 0:
            results.append({
                'group': group,
                'score': score,
                'parsed': parsed,
                'reasons': match_reasons
            })
    
    # Сортируем по релевантности
    results.sort(key=lambda x: x['score'], reverse=True)
    
    # Форматируем для вывода
    formatted_results = []
    for result in results[:limit]:
        group = result['group']
        parsed = result['parsed']
        
        # Красивое отображение
        display_name = f"{parsed['simple']} (ID: {group['id']})"
        
        formatted_results.append({
            'id': group['id'],
            'display': display_name,
            'full_name': group['original_name'],
            'score': result['score'],
            'reasons': result['reasons']
        })
    
    return formatted_results

def get_popular_directions():
    """Возвращает популярные направления"""
    all_groups = get_all_groups_cached()
    directions = {}
    
    for group in all_groups:
        parsed = parse_group_name(group['original_name'])
        if parsed['direction']:
            directions[parsed['direction']] = directions.get(parsed['direction'], 0) + 1
    
    # Сортируем по популярности
    sorted_dirs = sorted(directions.items(), key=lambda x: x[1], reverse=True)
    return [dir_name for dir_name, count in sorted_dirs[:10]]

def get_groups_by_direction(direction):
    """Получает группы по направлению"""
    all_groups = get_all_groups_cached()
    filtered = []
    
    for group in all_groups:
        parsed = parse_group_name(group['original_name'])
        if parsed['direction'] == direction:
            filtered.append(group)
    
    return filtered[:50]  # Ограничиваем