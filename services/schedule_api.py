import requests
from datetime import datetime, timedelta

def get_schedule_from_api(group_id="115", show_past=True):
    try:
        url = "https://schedule.mstimetables.ru/api/publications/group/lessons"
        
        payload = {
            "groupId": group_id,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "publicationId": "cdb2a14c-a891-4f9f-b56c-7e8eb559c766"
        }
        
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "TelegramBot/1.0"
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return format_schedule_improved(data, show_past, group_id)
        else:
            return f"❌ Ошибка API: статус {response.status_code}"
            
    except Exception as e:
        return f"⚠️ Ошибка: {str(e)}"

def format_schedule_improved(data, show_past=True, requested_group_id=None):
    """Улучшенное форматирование - показывает ВСЕ группы занятия"""
    if not data or 'lessons' not in data:
        return "📅 На сегодня занятий нет"
    
    lessons = data['lessons']
    
    if not lessons:
        return "📅 На сегодня занятий нет"
    
    # Сортируем по времени
    lessons.sort(key=lambda x: x.get('lesson', 99))
    
    # Текущее время
    now = datetime.now()
    current_time = now.strftime("%H:%M")
    
    result = ["📅 <b>Расписание на сегодня</b>\n"]
    
    valid_lessons = 0
    
    for lesson in lessons:
        # 1. Предмет
        subject = lesson.get('subject', {}).get('name', 'Не указано') if 'subject' in lesson else 'Не указано'
        
        # 2. Время
        time_start = lesson.get('startTime', '??:??')
        time_end = lesson.get('endTime', '??:??')
        
        # 3. Преподаватель
        teacher = None
        if 'teachers' in lesson and lesson['teachers']:
            teacher = lesson['teachers'][0].get('fio', '')
        
        # 4. Аудитория
        room = lesson.get('cabinet', '')
        
        # 5. ВСЕ группы этого занятия (объединенные)
        all_groups = []
        if 'unionGroups' in lesson:
            for ug in lesson['unionGroups']:
                if 'group' in ug and 'name' in ug['group']:
                    group_name = ug['group']['name']
                    # Упрощаем название группы
                    simple_name = simplify_group_name(group_name)
                    all_groups.append(simple_name)
        
        # 6. Проверяем, прошло ли занятие (только для фильтрации)
        start_min = lesson.get('startTimeMin', 0)
        end_min = lesson.get('endTimeMin', 0)
        is_past = end_min < (now.hour * 60 + now.minute) if end_min > 0 else False
        
        # Показываем только если нужно
        if show_past or not is_past:
            # Номер пары и время
            pair_num = lesson.get('lesson', '?')
            result.append(f"<b>{pair_num}. {time_start} - {time_end}</b>")
            
            # Предмет
            result.append(f"   📚 {subject}")
            
            # Показываем ВСЕ группы (если их больше 1)
            if len(all_groups) > 0:
                if len(all_groups) == 1:
                    result.append(f"   👥 Группа: {all_groups[0]}")
                else:
                    result.append(f"   👥 Объединенные группы:")
                    for group in all_groups:
                        # Выделяем запрошенную группу
                        if requested_group_id and str(requested_group_id) in group:
                            result.append(f"      • <b>{group}</b> (ваша)")
                        else:
                            result.append(f"      • {group}")
            
            # Преподаватель
            if teacher:
                result.append(f"   👨‍🏫 {teacher}")
            
            # Аудитория
            if room:
                result.append(f"   🏫 {room}")
            
            result.append("")  # Пустая строка
            valid_lessons += 1
    
    if valid_lessons == 0:
        return "📅 На сегодня занятий нет"
    
    # Информация о запрошенной группе
    if 'group' in data and 'name' in data['group']:
        group_name = simplify_group_name(data['group']['name'])
        result.append(f"\n👥 <i>Запрошено для: {group_name}</i>")
    
    return "\n".join(result)

def simplify_group_name(full_name):
    """Упрощает название группы"""
    if not full_name:
        return "Группа"
    
    # Берем только первую часть до запятой
    main_part = full_name.split(',')[0].strip()
    
    # Упрощаем дальше
    parts = main_part.split('.')
    if len(parts) >= 4:
        # Формат: 01-23.ИСИП.ОД.9 → ИСИП-9 (2023)
        year_part = parts[0]
        year = year_part.split('-')[1] if '-' in year_part else year_part
        direction = parts[1] if len(parts) > 1 else ""
        number = parts[3] if len(parts) > 3 else ""
        
        # Ищем цифры в номере
        import re
        numbers = re.findall(r'\d+', number)
        group_num = numbers[0] if numbers else ""
        
        if direction and group_num:
            return f"{direction}-{group_num} ({year})"
        elif direction:
            return f"{direction} ({year})"
    
    return main_part

def get_tomorrow_schedule(group_id="115"):
    try:
        url = "https://schedule.mstimetables.ru/api/publications/group/lessons"
        
        tomorrow = datetime.now() + timedelta(days=1)
        
        payload = {
            "groupId": group_id,
            "date": tomorrow.strftime("%Y-%m-%d"),
            "publicationId": "cdb2a14c-a891-4f9f-b56c-7e8eb559c766"
        }
        
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "TelegramBot/1.0"
        }
        
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            return format_schedule_for_date(data, tomorrow.strftime("%d.%m.%Y"), group_id)
        else:
            return "❌ Не удалось получить расписание на завтра"
            
    except Exception as e:
        return f"⚠️ Ошибка: {str(e)}"

def format_schedule_for_date(data, date_str, group_id):
    """Форматирование для конкретной даты"""
    result = format_schedule_improved(data, show_past=True, requested_group_id=group_id)
    return result.replace("Расписание на сегодня", f"Расписание на {date_str}")
def get_schedule_for_all_groups(group_ids):
    """Получает расписание для нескольких групп"""
    results = []
    
    for group_id in group_ids:
        try:
            schedule = get_schedule_from_api(group_id, show_past=True)
            # Извлекаем только текст без заголовка
            if "Расписание на сегодня" in schedule:
                lines = schedule.split('\n')
                # Пропускаем заголовок
                content = '\n'.join(lines[1:]) if len(lines) > 1 else schedule
                results.append(f"👥 Группа {group_id}:\n{content}")
        except:
            continue
    
    if not results:
        return "❌ Не удалось получить расписание"
    
    return "\n\n".join(results)