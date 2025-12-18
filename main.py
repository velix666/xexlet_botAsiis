import os
import asyncio
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery

from services.user_data import get_user_group, set_user_group
from services.schedule_api import get_schedule_from_api, get_tomorrow_schedule
from keyboards.group_keyboard import (
    create_main_group_keyboard,
    create_search_input_keyboard,
    create_search_results_keyboard,
    create_directions_keyboard,
    create_groups_by_direction_keyboard,
    create_confirmation_keyboard
)

def load_bot_token():
    load_dotenv()
    token = os.getenv('BOT_TOKEN')
    
    if token:
        print('✅ Токен загружен из .env файла')
        return token
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write('BOT_TOKEN=8111198657:AAGcbP1J90dB2cUbj4xhZvMkp2ceHWSJDmw')
        print('✅ Создан файл .env с токеном')
    
    return '8111198657:AAGcbP1J90dB2cUbj4xhZvMkp2ceHWSJDmw'

BOT_TOKEN = load_bot_token()
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Состояния для выбора группы
group_selection_state = {}

# ========== ОСНОВНЫЕ КОМАНДЫ ==========
@dp.message(Command('start'))
async def start_cmd(message: types.Message):
    user_group = get_user_group(message.from_user.id)
    await message.answer(
        f'👋 Привет, {message.from_user.first_name}!\n'
        f'Я бот для расписания МГТУ.\n'
        f'Ваша текущая группа: <b>{user_group}</b>\n\n'
        '📌 <b>Основные команды:</b>\n'
        '/schedule - Расписание на сегодня\n'
        '/tomorrow - Расписание на завтра\n'
        '/changegroup - Сменить группу\n'
        '/mygroup - Моя группа\n'
        '/help - Справка',
        parse_mode='HTML'
    )

@dp.message(Command('help'))
async def help_cmd(message: types.Message):
    help_text = (
        "🆘 <b>Справка по боту</b>\n\n"
        "<b>Расписание:</b>\n"
        "/schedule - Расписание на сегодня (все занятия)\n"
        "/next - Только ближайшие занятия\n"
        "/tomorrow - Расписание на завтра\n\n"
        "<b>Управление группой:</b>\n"
        "/changegroup - Выбрать группу (интерактивно)\n"
        "/mygroup - Показать мою группу\n"
        "/searchgroup [название] - Поиск группы\n\n"
        "<b>Примеры поиска:</b>\n"
        "<code>/searchgroup ИСИП</code>\n"
        "<code>/searchgroup 115</code>\n"
        "<code>/searchgroup 9</code>"
    )
    await message.answer(help_text, parse_mode='HTML')

@dp.message(Command('schedule'))
async def schedule_cmd(message: types.Message):
    user_group = get_user_group(message.from_user.id)
    await message.answer(f'📡 Запрашиваю расписание для группы {user_group}...')
    result = get_schedule_from_api(user_group, show_past=True)
    await message.answer(result, parse_mode='HTML')

@dp.message(Command('next'))
async def next_cmd(message: types.Message):
    user_group = get_user_group(message.from_user.id)
    result = get_schedule_from_api(user_group, show_past=False)
    await message.answer(result, parse_mode='HTML')

@dp.message(Command('tomorrow'))
async def tomorrow_cmd(message: types.Message):
    user_group = get_user_group(message.from_user.id)
    await message.answer(f'📡 Запрашиваю расписание на завтра...')
    result = get_tomorrow_schedule(user_group)
    await message.answer(result, parse_mode='HTML')

@dp.message(Command('changegroup'))
async def changegroup_cmd(message: types.Message):
    keyboard, text = create_main_group_keyboard()
    await message.answer(text, reply_markup=keyboard, parse_mode='HTML')
    group_selection_state[message.from_user.id] = 'main_menu'

@dp.message(Command('searchgroup'))
async def searchgroup_cmd(message: types.Message, command: CommandObject):
    if command.args:
        keyboard, text = create_search_results_keyboard(command.args)
        await message.answer(text, reply_markup=keyboard, parse_mode='HTML')
    else:
        keyboard, text = create_search_input_keyboard()
        await message.answer(text, reply_markup=keyboard, parse_mode='HTML')
        group_selection_state[message.from_user.id] = 'waiting_search_input'

@dp.message(Command('mygroup'))
async def mygroup_cmd(message: types.Message):
    user_group = get_user_group(message.from_user.id)
    await message.answer(
        f'📋 <b>Ваша текущая группа:</b>\n'
        f'• ID: <code>{user_group}</code>\n\n'
        f'<b>Изменить группу:</b>\n'
        f'/changegroup - интерактивный выбор\n'
        f'/searchgroup [название] - поиск группы\n\n'
        f'<b>Расписание:</b>\n'
        f'• /schedule - на сегодня\n'
        f'• /next - только ближайшие\n'
        f'• /tomorrow - на завтра',
        parse_mode='HTML'
    )

# ========== ОБРАБОТКА ВВОДА ==========
@dp.message(F.text & (F.from_user.id.in_(group_selection_state)))
async def handle_group_search_input(message: types.Message):
    state = group_selection_state.get(message.from_user.id)
    
    if state == 'waiting_search_input':
        search_term = message.text
        keyboard, text = create_search_results_keyboard(search_term)
        await message.answer(text, reply_markup=keyboard, parse_mode='HTML')
        del group_selection_state[message.from_user.id]

# ========== CALLBACK ОБРАБОТЧИКИ ==========
@dp.callback_query(F.data == "group_main_menu")
async def handle_main_menu(callback: CallbackQuery):
    keyboard, text = create_main_group_keyboard()
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    group_selection_state[callback.from_user.id] = 'main_menu'
    await callback.answer()

@dp.callback_query(F.data == "group_search_name")
async def handle_search_name(callback: CallbackQuery):
    keyboard, text = create_search_input_keyboard()
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    group_selection_state[callback.from_user.id] = 'waiting_search_input'
    await callback.answer()

@dp.callback_query(F.data.startswith("quick_search_"))
async def handle_quick_search(callback: CallbackQuery):
    search_term = callback.data.split('_')[2]
    keyboard, text = create_search_results_keyboard(search_term)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

@dp.callback_query(F.data == "group_by_direction")
async def handle_by_direction(callback: CallbackQuery):
    keyboard, text = create_directions_keyboard()
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

@dp.callback_query(F.data.startswith("direction_"))
async def handle_direction_select(callback: CallbackQuery):
    if callback.data.startswith("direction_page_"):
        parts = callback.data.split('_')
        direction = parts[2]
        page = int(parts[3])
        keyboard, text = create_groups_by_direction_keyboard(direction, page)
    else:
        direction = callback.data.split('_')[1]
        keyboard, text = create_groups_by_direction_keyboard(direction)
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

@dp.callback_query(F.data.startswith("search_page_"))
async def handle_search_page(callback: CallbackQuery):
    parts = callback.data.split('_')
    search_term = parts[2]
    page = int(parts[3])
    keyboard, text = create_search_results_keyboard(search_term, page)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

@dp.callback_query(F.data.startswith("select_group_"))
async def handle_group_select(callback: CallbackQuery):
    group_id = callback.data.split('_')[2]
    
    # Тестовые данные группы
    test_groups = {
        115: "01-23.ИСИП.ОД.9, 01-24.ИСИП.ОФ.11-РНД",
        116: "01-23.ПИ.ОД.10, 01-24.ПИ.ОФ.12-РНД",
        117: "01-23.ИСИП.ОД.11, 01-24.ИСИП.ОФ.13",
        118: "01-24.ИСИП.ОД.11, 15.ИСИП.24.ОФ.С.3.ХК.Д",
        119: "01-23.ПИ.ОД.9, 01-24.ПИ.ОФ.11",
        120: "01-22.ИСИП.ОД.8, 01-23.ИСИП.ОФ.10",
    }
    
    group_name = test_groups.get(int(group_id), f"Группа {group_id}")
    keyboard, text = create_confirmation_keyboard(group_id, group_name)
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

@dp.callback_query(F.data.startswith("confirm_group_"))
async def handle_group_confirm(callback: CallbackQuery):
    group_id = callback.data.split('_')[2]
    set_user_group(callback.from_user.id, group_id)
    
    await callback.message.edit_text(
        f"✅ <b>Группа установлена!</b>\n\n"
        f"Теперь ваша группа: <b>{group_id}</b>\n\n"
        f"Используйте команды:\n"
        f"• /schedule - расписание на сегодня\n"
        f"• /next - только ближайшие занятия\n"
        f"• /tomorrow - расписание на завтра\n"
        f"• /changegroup - сменить группу",
        parse_mode='HTML'
    )
    await callback.answer()

@dp.callback_query(F.data == "cancel_group_select")
async def handle_cancel_select(callback: CallbackQuery):
    await callback.message.edit_text("❌ Выбор группы отменен")
    await callback.answer()

@dp.message(Command('allschedule'))
async def allschedule_cmd(message: types.Message):
    """Расписание для вашей группы и связанных"""
    user_group = get_user_group(message.from_user.id)
    
    # Можно задать список связанных групп
    related_groups = [user_group, "116", "117"]  # Пример
    
    await message.answer(f'📡 Запрашиваю расписание для {len(related_groups)} групп...')
    
    from services.schedule_api import get_schedule_for_all_groups
    result = get_schedule_for_all_groups(related_groups)
    
    await message.answer(result[:4000], parse_mode='HTML')  # Ограничение Telegram

# ========== ЗАПУСК ==========
async def main():
    print('=' * 50)
    print('🚀 БОТ ЗАПУЩЕН')
    print('✨ Полная версия с выбором группы')
    print('📍 Команды: /start, /help, /changegroup, /schedule')
    print('=' * 50)
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('\n🛑 Бот остановлен')