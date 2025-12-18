import requests
from datetime import datetime, timedelta

def get_schedule_from_api(group_id="115", show_past=True):
    """Получает расписание с API MSTimetables"""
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
            return format_schedule(data, show_past)
        else:
            return f"❌ Ошибка API: статус {response.status_code}"
            
    except requests.exceptions.Timeout:
        return "⚠️ Превышено время ожидания ответа"
    except Exception as e:
        return f"⚠️ Ошибка: {str(e)[:50]}"

def get_tomorrow_schedule(group_id="115"):
    """Получает расписание на завтра"""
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
            return format_schedule_for_date(data, tomorrow.strftime("%d.%m.%Y"))
        else:
            return "❌ Не удалось получить расписание на завтра"
            
    except Exception as e:
        return f"⚠️ Ошибка: {str(e)[:50]}"

def format_schedule(data, show_past=True):
    """Форматирует JSON в читаемый текст для сегодня"""
    if not data:
        return "📅 На сегодня занятий нет"
    
    # Ищем список занятий
    lessons = []
    if isinstance(data, list):
        lessons = data
    elif isinstance(data, dict) and "lessons" in data:
        lessons = data["lessons"]
    
    if not lessons:
        return "📅 На сегодня занятий нет"
    
    # Сортируем по времени
    try:
        lessons.sort(key=lambda x: x.get("beginLesson", "99:99"))
    except:
        pass
    
    # Текущее время
    now = datetime.now()
    current_time = now.strftime("%H:%M")
    
    result = ["📅 <b>Расписание на сегодня</b>\n"]
    
    for i, lesson in enumerate(lessons, 1):
        subject = lesson.get("name", "Не указано")
        time_start = lesson.get("beginLesson", "??:??")
        time_end = lesson.get("endLesson", "??:??")
        teacher = lesson.get("lecturer") or lesson.get("teacher")
        room = lesson.get("auditorium") or lesson.get("room")
        
        # Проверяем, прошло ли занятие
        is_past = time_start < current_time if time_start != "??:??" else False
        
        # Показываем только если нужно
        if show_past or not is_past:
            # Маркер текущего занятия
            time_marker = "⏳" if time_start <= current_time <= time_end else ""
            
            result.append(f"{i}. <b>{time_start} - {time_end}</b> {time_marker}")
            result.append(f"   📚 {subject}")
            if teacher:
                result.append(f"   👨‍🏫 {teacher}")
            if room:
                result.append(f"   🏫 Ауд. {room}")
            result.append("")
    
    if len(result) == 1:
        return "📅 На сегодня занятий нет"
    
    return "\n".join(result)

def format_schedule_for_date(data, date_str):
    """Форматирует расписание для конкретной даты"""
    if not data:
        return f"📅 На {date_str} занятий нет"
    
    lessons = []
    if isinstance(data, list):
        lessons = data
    elif isinstance(data, dict) and "lessons" in data:
        lessons = data["lessons"]
    
    if not lessons:
        return f"📅 На {date_str} занятий нет"
    
    result = [f"📅 <b>Расписание на {date_str}</b>\n"]
    
    for i, lesson in enumerate(lessons, 1):
        subject = lesson.get("name", "Не указано")
        time_start = lesson.get("beginLesson", "??:??")
        time_end = lesson.get("endLesson", "??:??")
        
        if subject and subject != "Не указано":
            result.append(f"{i}. <b>{time_start} - {time_end}</b>")
            result.append(f"   📚 {subject}")
            result.append("")
    
    if len(result) == 1:
        return f"📅 На {date_str} занятий нет"
    
    return "\n".join(result)