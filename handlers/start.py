from aiogram import types
from aiogram.filters import Command

async def cmd_start(message: types.Message):
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n"
        "Я бот для расписания.\n\n"
        "Команды:\n"
        "/schedule - Расписание\n"
        "/help - Помощь"
    )

async def cmd_help(message: types.Message):
    await message.answer(
        "🆘 <b>Помощь</b>\n\n"
        "/start - Начать работу\n"
        "/schedule - Расписание\n"
        "/help - Эта справка"
    )