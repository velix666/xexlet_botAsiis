from aiogram import types
from aiogram.filters import Command

async def cmd_events(message: types.Message):
    text = (
        "📌 <b>Ближайшие мероприятия</b>\n\n"
        "• 25 мая - День открытых дверей\n"
        "• 28 мая - Хакатон по Python\n"
        "• 30 мая - Выставка проектов\n\n"
        "ℹ️ Подробнее на сайте университета"
    )
    await message.answer(text, parse_mode="HTML")

async def cmd_faq(message: types.Message):
    text = (
        "❓ <b>Частые вопросы</b>\n\n"
        "1. Где найти учебный план?\n"
        "   → На портале университета\n\n"
        "2. Как получить справку?\n"
        "   → В деканате (каб. 101)\n\n"
        "3. Контакты техподдержки?\n"
        "   → support@university.ru"
    )
    await message.answer(text, parse_mode="HTML")