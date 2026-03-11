from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from database.session import get_db
from database.crud import UserCRUD, SourceCRUD
from bot.keyboards.inline import get_sources_keyboard, get_settings_keyboard, get_count_keyboard

router = Router()

@router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    async for db in get_db():
        user = await UserCRUD.get_or_create(
            db, 
            message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )
    
    text = (
        "👋 Привет! Я бот для сбора новостных заголовков.\n\n"
        "📰 Доступные команды:\n"
        "/news - получить последние новости\n"
        "/settings - настройки бота\n"
        "/subscribe - управление подписками\n"
        "/sources - список доступных источников\n"
        "/help - помощь\n\n"
        "Выберите действие:"
    )
    
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="📰 Последние новости", callback_data="get_news")],
        [types.InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")],
        [types.InlineKeyboardButton(text="🔔 Управление подписками", callback_data="manage_subscriptions")]
    ])
    
    await message.answer(text, reply_markup=keyboard)

@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    text = (
        "ℹ️ Справка по использованию бота:\n\n"
        "/news - получить последние новости (можно указать источник, например: /news bloomberg)\n"
        "/settings - настроить источник по умолчанию и количество новостей\n"
        "/subscribe - управление подписками на рассылку\n"
        "/sources - список доступных источников\n\n"
        "Доступные источники: bloomberg, kommersant, reuters, rbc"
    )
    await message.answer(text)

@router.message(Command("sources"))
async def cmd_sources(message: Message):
    """Обработчик команды /sources"""
    async for db in get_db():
        sources = await SourceCRUD.get_all(db)
        text = "📰 Доступные источники:\n\n"
        for source in sources:
            text += f"• {source.name.capitalize()}: {source.url}\n"
    
    await message.answer(text)

@router.message(Command("settings"))
async def cmd_settings(message: Message):
    """Обработчик команды /settings"""
    async for db in get_db():
        user = await UserCRUD.get_or_create(db, message.from_user.id)
        
    keyboard = get_settings_keyboard(user.default_source, user.news_per_page)
    await message.answer("⚙️ Настройки бота:", reply_markup=keyboard)

@router.callback_query(lambda c: c.data == "settings")
async def callback_settings(callback: CallbackQuery):
    """Обработчик кнопки настроек"""
    async for db in get_db():
        user = await UserCRUD.get_or_create(db, callback.from_user.id)
    
    keyboard = get_settings_keyboard(user.default_source, user.news_per_page)
    await callback.message.edit_text("⚙️ Настройки бота:", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data == "set_default_source")
async def callback_set_default_source(callback: CallbackQuery):
    """Выбор источника по умолчанию"""
    async for db in get_db():
        sources = await SourceCRUD.get_all(db)
    
    keyboard = get_sources_keyboard(sources, "set_default")
    await callback.message.edit_text("Выберите источник по умолчанию:", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data == "set_news_count")
async def callback_set_news_count(callback: CallbackQuery):
    """Выбор количества новостей"""
    keyboard = get_count_keyboard()
    await callback.message.edit_text("Выберите количество новостей для отображения:", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("set_default:"))
async def callback_set_default(callback: CallbackQuery):
    """Установка источника по умолчанию"""
    source_name = callback.data.split(":")[1]
    
    async for db in get_db():
        await UserCRUD.update_settings(db, callback.from_user.id, default_source=source_name)
        user = await UserCRUD.get_or_create(db, callback.from_user.id)
    
    await callback.answer(f"Источник по умолчанию установлен: {source_name.capitalize()}")
    
    keyboard = get_settings_keyboard(source_name, user.news_per_page)
    await callback.message.edit_text("⚙️ Настройки обновлены!", reply_markup=keyboard)

@router.callback_query(lambda c: c.data.startswith("count:"))
async def callback_set_count(callback: CallbackQuery):
    """Установка количества новостей"""
    count = int(callback.data.split(":")[1])
    
    async for db in get_db():
        await UserCRUD.update_settings(db, callback.from_user.id, news_per_page=count)
        user = await UserCRUD.get_or_create(db, callback.from_user.id)
    
    await callback.answer(f"Количество новостей установлено: {count}")
    
    keyboard = get_settings_keyboard(user.default_source, count)
    await callback.message.edit_text("⚙️ Настройки обновлены!", reply_markup=keyboard)

@router.callback_query(lambda c: c.data == "back_to_settings")
async def callback_back_to_settings(callback: CallbackQuery):
    """Возврат к настройкам"""
    async for db in get_db():
        user = await UserCRUD.get_or_create(db, callback.from_user.id)
    
    keyboard = get_settings_keyboard(user.default_source, user.news_per_page)
    await callback.message.edit_text("⚙️ Настройки бота:", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data == "back_to_menu")
async def callback_back_to_menu(callback: CallbackQuery):
    """Возврат в главное меню"""
    keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="📰 Последние новости", callback_data="get_news")],
        [types.InlineKeyboardButton(text="⚙️ Настройки", callback_data="settings")],
        [types.InlineKeyboardButton(text="🔔 Управление подписками", callback_data="manage_subscriptions")]
    ])
    
    await callback.message.edit_text("Главное меню:", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data == "cancel")
async def callback_cancel(callback: CallbackQuery):
    """Отмена действия"""
    await callback.message.delete()
    await callback.answer("Действие отменено")