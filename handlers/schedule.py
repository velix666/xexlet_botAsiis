from aiogram import types
from aiogram.filters import Command
from services.schedule_fetcher import schedule_fetcher
from services.formatters import format_schedule_response
from config import DEFAULT_GROUP_ID

async def cmd_schedule(message: types.Message):
    """Обработчик команды /schedule"""
    await message.answer_chat_action("typing")
    
    # Получаем данные
    data = schedule_fetcher.fetch_schedule(DEFAULT_GROUP_ID)
    
    # Форматируем ответ
    response_text = format_schedule_response(data)
    
    await message.answer(response_text, parse_mode="HTML")

# Обработчик кнопки "Расписание"
async def button_schedule(message: types.Message):
    await cmd_schedule(message)