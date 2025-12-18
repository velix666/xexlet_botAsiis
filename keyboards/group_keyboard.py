# keyboards/group_keyboard.py
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# ========== ГЛАВНОЕ МЕНЮ ВЫБОРА ГРУППЫ ==========
def create_main_group_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🔍 Поиск по названию", callback_data="group_search_name"),
                InlineKeyboardButton(text="🎓 По направлениям", callback_data="group_by_direction")
            ],
            [
                InlineKeyboardButton(text="📅 По году набора", callback_data="group_by_year"),
                InlineKeyboardButton(text="🔢 По номеру группы", callback_data="group_by_number")
            ],
            [
                InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_group_select")
            ]
        ]
    )
    
    message_text = (
        "🎯 <b>Как найти свою группу?</b>\n\n"
        "1. <b>Поиск по названию</b> - введите часть названия\n"
        "2. <b>По направлениям</b> - выберите направление (ИСИП, ПИ и т.д.)\n"
        "3. <b>По году</b> - 2023, 2024, 2025\n"
        "4. <b>По номеру</b> - 9, 11, 15 и т.д.\n\n"
        "<i>Самый быстрый способ: введите номер группы</i>"
    )
    
    return keyboard, message_text

# ========== ПОИСК ПО НАЗВАНИЮ ==========
def create_search_input_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🎓 По направлениям", callback_data="group_by_direction"),
                InlineKeyboardButton(text="🔢 Примеры поиска", callback_data="search_examples")
            ],
            [
                InlineKeyboardButton(text="🏠 В главное меню", callback_data="group_main_menu")
            ]
        ]
    )
    
    message_text = (
        "🔍 <b>Поиск группы</b>\n\n"
        "<b>Введите в чат:</b>\n"
        "• Номер группы: <code>9</code>, <code>11</code>, <code>15</code>\n"
        "• Направление: <code>ИСИП</code>, <code>ПИ</code>\n"
        "• Часть названия: <code>23.ИСИП</code>\n"
        "• ID группы: <code>115</code>\n\n"
        "<i>Или выберите другой способ поиска</i>"
    )
    
    return keyboard, message_text

# ========== ПРИМЕРЫ ПОИСКА ==========
def create_search_examples_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="9", callback_data="quick_search_9"),
                InlineKeyboardButton(text="11", callback_data="quick_search_11"),
                InlineKeyboardButton(text="15", callback_data="quick_search_15")
            ],
            [
                InlineKeyboardButton(text="ИСИП", callback_data="quick_search_ИСИП"),
                InlineKeyboardButton(text="23", callback_data="quick_search_23"),
                InlineKeyboardButton(text="2024", callback_data="quick_search_2024")
            ],
            [
                InlineKeyboardButton(text="↩️ Назад к поиску", callback_data="group_search_name")
            ]
        ]
    )
    
    message_text = (
        "🔄 <b>Быстрый поиск:</b>\n\n"
        "Нажмите на пример для поиска\n"
        "Или введите свой запрос в чат"
    )
    
    return keyboard, message_text

# ========== УПРОЩЕННЫЕ РЕЗУЛЬТАТЫ ПОИСКА ==========
def create_search_results_keyboard(search_term="", page=0):
    # Временный список групп для демонстрации
    test_groups = [
        {"id": 115, "name": "01-23.ИСИП.ОД.9, 01-24.ИСИП.ОФ.11-РНД"},
        {"id": 116, "name": "01-23.ПИ.ОД.10, 01-24.ПИ.ОФ.12-РНД"},
        {"id": 117, "name": "01-23.ИСИП.ОД.11, 01-24.ИСИП.ОФ.13"},
        {"id": 118, "name": "01-24.ИСИП.ОД.11, 15.ИСИП.24.ОФ.С.3.ХК.Д"},
        {"id": 119, "name": "01-23.ПИ.ОД.9, 01-24.ПИ.ОФ.11"},
        {"id": 120, "name": "01-22.ИСИП.ОД.8, 01-23.ИСИП.ОФ.10"},
    ]
    
    # Фильтруем по поисковому запросу
    filtered = []
    if search_term:
        search_lower = search_term.lower()
        for group in test_groups:
            if (search_lower in str(group["id"]) or 
                search_lower in group["name"].lower()):
                filtered.append(group)
    else:
        filtered = test_groups
    
    # Пагинация
    items_per_page = 4
    total = len(filtered)
    total_pages = (total + items_per_page - 1) // items_per_page
    page = max(0, min(page, total_pages - 1))
    
    start = page * items_per_page
    end = start + items_per_page
    page_groups = filtered[start:end]
    
    # Создаем кнопки
    keyboard = []
    for group in page_groups:
        # Упрощаем название для кнопки
        simple_name = group["name"].split(",")[0]
        if len(simple_name) > 30:
            simple_name = simple_name[:27] + "..."
        
        keyboard.append([
            InlineKeyboardButton(
                text=f"{simple_name} (ID: {group['id']})",
                callback_data=f"select_group_{group['id']}"
            )
        ])
    
    # Навигация
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"search_page_{search_term}_{page-1}"
            )
        )
    
    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton(
                text="Вперёд ➡️",
                callback_data=f"search_page_{search_term}_{page+1}"
            )
        )
    
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    # Кнопки действий
    keyboard.append([
        InlineKeyboardButton(text="🔍 Новый поиск", callback_data="group_search_name"),
        InlineKeyboardButton(text="🏠 В главное меню", callback_data="group_main_menu")
    ])
    
    message_text = (
        f"🔍 <b>Результаты поиска: '{search_term or 'все группы'}'</b>\n\n"
        f"Страница {page + 1} из {total_pages}\n"
        f"Найдено групп: {total}"
    )
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard), message_text

# ========== ВЫБОР ПО НАПРАВЛЕНИЮ ==========
def create_directions_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="ИСИП", callback_data="direction_ИСИП"),
                InlineKeyboardButton(text="ПИ", callback_data="direction_ПИ")
            ],
            [
                InlineKeyboardButton(text="ИБ", callback_data="direction_ИБ"),
                InlineKeyboardButton(text="КС", callback_data="direction_КС")
            ],
            [
                InlineKeyboardButton(text="↩️ Назад", callback_data="group_main_menu"),
                InlineKeyboardButton(text="🔍 Другой поиск", callback_data="group_search_name")
            ]
        ]
    )
    
    message_text = (
        "🎓 <b>Выберите направление:</b>\n\n"
        "• ИСИП - Информационные системы и программирование\n"
        "• ПИ - Прикладная информатика\n"
        "• ИБ - Информационная безопасность\n"
        "• КС - Компьютерные сети\n\n"
        "Нажмите на направление, чтобы увидеть группы"
    )
    
    return keyboard, message_text

# ========== ГРУППЫ ПО НАПРАВЛЕНИЮ ==========
def create_groups_by_direction_keyboard(direction, page=0):
    # Группы для каждого направления
    direction_groups = {
        "ИСИП": [115, 117, 118, 120],
        "ПИ": [116, 119],
        "ИБ": [121, 122],
        "КС": [123, 124]
    }
    
    group_ids = direction_groups.get(direction, [])
    test_groups = [
        {"id": 115, "name": "01-23.ИСИП.ОД.9, 01-24.ИСИП.ОФ.11-РНД"},
        {"id": 116, "name": "01-23.ПИ.ОД.10, 01-24.ПИ.ОФ.12-РНД"},
        {"id": 117, "name": "01-23.ИСИП.ОД.11, 01-24.ИСИП.ОФ.13"},
        {"id": 118, "name": "01-24.ИСИП.ОД.11, 15.ИСИП.24.ОФ.С.3.ХК.Д"},
        {"id": 119, "name": "01-23.ПИ.ОД.9, 01-24.ПИ.ОФ.11"},
        {"id": 120, "name": "01-22.ИСИП.ОД.8, 01-23.ИСИП.ОФ.10"},
        {"id": 121, "name": "01-23.ИБ.ОД.7, 01-24.ИБ.ОФ.9"},
        {"id": 122, "name": "01-22.ИБ.ОД.6, 01-23.ИБ.ОФ.8"},
        {"id": 123, "name": "01-23.КС.ОД.5, 01-24.КС.ОФ.7"},
        {"id": 124, "name": "01-22.КС.ОД.4, 01-23.КС.ОФ.6"},
    ]
    
    # Фильтруем по направлению
    filtered = [g for g in test_groups if g["id"] in group_ids]
    
    # Пагинация
    items_per_page = 4
    total = len(filtered)
    total_pages = (total + items_per_page - 1) // items_per_page
    page = max(0, min(page, total_pages - 1))
    
    start = page * items_per_page
    end = start + items_per_page
    page_groups = filtered[start:end]
    
    # Создаем кнопки
    keyboard = []
    for group in page_groups:
        simple_name = group["name"].split(",")[0]
        if len(simple_name) > 30:
            simple_name = simple_name[:27] + "..."
        
        keyboard.append([
            InlineKeyboardButton(
                text=f"{simple_name} (ID: {group['id']})",
                callback_data=f"select_group_{group['id']}"
            )
        ])
    
    # Навигация
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data=f"direction_page_{direction}_{page-1}"
            )
        )
    
    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton(
                text="Вперёд ➡️",
                callback_data=f"direction_page_{direction}_{page+1}"
            )
        )
    
    if nav_buttons:
        keyboard.append(nav_buttons)
    
    # Кнопки действий
    keyboard.append([
        InlineKeyboardButton(text="↩️ Назад к направлениям", callback_data="group_by_direction"),
        InlineKeyboardButton(text="🏠 В главное меню", callback_data="group_main_menu")
    ])
    
    message_text = (
        f"🎓 <b>Группы направления {direction}</b>\n\n"
        f"Страница {page + 1} из {total_pages}\n"
        f"Всего групп: {total}"
    )
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard), message_text

# ========== ПОДТВЕРЖДЕНИЕ ВЫБОРА ==========
def create_confirmation_keyboard(group_id, group_name):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"✅ Выбрать эту группу",
                    callback_data=f"confirm_group_{group_id}"
                )
            ],
            [
                InlineKeyboardButton(text="🔍 Искать другую", callback_data="group_main_menu"),
                InlineKeyboardButton(text="🏠 Отмена", callback_data="cancel_group_select")
            ]
        ]
    )
    
    # Упрощаем название группы
    simple_name = group_name.split(",")[0]
    
    message_text = (
        f"🎯 <b>Вы выбрали:</b>\n\n"
        f"• <b>{simple_name}</b>\n"
        f"• ID: <code>{group_id}</code>\n\n"
        f"<i>Полное название:</i>\n{group_name[:100]}..."
    )
    
    return keyboard, message_text