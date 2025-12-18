from datetime import datetime

def format_schedule_response(data: dict, date: str = None) -> str:
    """Форматирует данные расписания для Telegram"""
    if not data:
        return "❌ Не удалось получить расписание."
    
    if date is None:
        date = datetime.now().strftime("%d.%m.%Y")
    
    # ⚠️ ЭТОТ БЛОК НУЖНО БУДЕТ НАСТРОИТЬ ПОСЛЕ ПОЛУЧЕНИЯ РЕАЛЬНОГО ОТВЕТА API
    lessons = data.get('lessons', []) or data.get('data', [])
    
    if not lessons:
        return f"📅 На {date} занятий нет."
    
    lines = [f"📅 <b>Расписание на {date}</b>\n"]
    
    for i, lesson in enumerate(lessons, 1):
        # Пример полей - замените на реальные из вашего API
        subject = lesson.get('discipline', 'Предмет')
        time_start = lesson.get('beginLesson', '??:??')
        time_end = lesson.get('endLesson', '??:??')
        teacher = lesson.get('lecturer', '')
        room = lesson.get('auditorium', '')
        
        lines.append(f"<b>{i}. {time_start} - {time_end}</b>")
        lines.append(f"   🎓 {subject}")
        if teacher:
            lines.append(f"   👨‍🏫 {teacher}")
        if room:
            lines.append(f"   🏫 {room}")
        lines.append("")
    
    return "\n".join(lines)