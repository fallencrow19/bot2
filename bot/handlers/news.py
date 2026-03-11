from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from database.session import get_db
from database.crud import UserCRUD, SourceCRUD, HeadlineCRUD
from bot.keyboards.inline import get_sources_keyboard
import re

router = Router()

def shorten_url(url: str) -> str:
    """Сокращает URL до домена"""
    match = re.search(r'https?://(?:www\.)?([^/]+)', url)
    if match:
        return match.group(1)
    return url

@router.message(Command("news"))
async def cmd_news(message: Message):
    """Обработчик команды /news"""
    args = message.text.split()
    
    if len(args) > 1:
        # Если указан конкретный источник
        source_name = args[1].lower()
        await send_news_from_source(message, source_name)
    else:
        # Показываем выбор источника
        async for db in get_db():
            sources = await SourceCRUD.get_all(db)
        
        keyboard = get_sources_keyboard(sources, "get_news")
        await message.answer("Выберите источник новостей:", reply_markup=keyboard)

@router.callback_query(lambda c: c.data == "get_news")
async def callback_get_news(callback: CallbackQuery):
    """Обработчик кнопки получения новостей"""
    async for db in get_db():
        sources = await SourceCRUD.get_all(db)
    
    keyboard = get_sources_keyboard(sources, "get_news")
    await callback.message.edit_text("Выберите источник новостей:", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("get_news:"))
async def callback_get_news_from_source(callback: CallbackQuery):
    """Получение новостей из выбранного источника"""
    source_name = callback.data.split(":")[1]
    await send_news_from_source(callback.message, source_name, is_callback=True)
    await callback.answer()

async def send_news_from_source(message, source_name: str, is_callback: bool = False):
    """Отправляет новости из указанного источника"""
    async for db in get_db():
        user = await UserCRUD.get_or_create(db, message.chat.id)
        source = await SourceCRUD.get_by_name(db, source_name)
        
        if not source:
            text = f"Источник '{source_name}' не найден. Используйте /sources для списка доступных источников."
            if is_callback:
                await message.edit_text(text)
            else:
                await message.answer(text)
            return
        
        headlines = await HeadlineCRUD.get_recent(db, source_name, limit=user.news_per_page)
        
        if not headlines:
            text = f"Нет новостей от источника {source_name.capitalize()}. Попробуйте позже."
            if is_callback:
                await message.edit_text(text)
            else:
                await message.answer(text)
            return
        
        response = f"📰 Последние новости из {source_name.capitalize()}:\n\n"
        for i, headline in enumerate(headlines, 1):
            short_url = shorten_url(headline.url)
            response += f"{i}. {headline.title}\n🔗 {short_url}\n\n"
        
        if is_callback:
            await message.edit_text(response, disable_web_page_preview=True)
        else:
            await message.answer(response, disable_web_page_preview=True)