from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List
from database.models import Source

def get_sources_keyboard(sources: List[Source], action: str = "select") -> InlineKeyboardMarkup:
    """Создает клавиатуру со списком источников"""
    keyboard = []
    for source in sources:
        callback_data = f"{action}:{source.name}"
        keyboard.append([InlineKeyboardButton(text=source.name.capitalize(), callback_data=callback_data)])
    
    if action == "subscribe":
        keyboard.append([InlineKeyboardButton(text="📋 Мои подписки", callback_data="my_subscriptions")])
    
    keyboard.append([InlineKeyboardButton(text="❌ Отмена", callback_data="cancel")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_subscriptions_keyboard(subscriptions) -> InlineKeyboardMarkup:
    """Создает клавиатуру для управления подписками"""
    keyboard = []
    for sub in subscriptions:
        source_name = sub.source.name.capitalize()
        callback_data = f"unsubscribe:{sub.source.name}"
        keyboard.append([InlineKeyboardButton(text=f"❌ Отписаться от {source_name}", callback_data=callback_data)])
    
    keyboard.append([InlineKeyboardButton(text="➕ Добавить подписку", callback_data="add_subscription")])
    keyboard.append([InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_settings_keyboard(current_source: str = None, current_count: int = 5) -> InlineKeyboardMarkup:
    """Создает клавиатуру для настроек"""
    source_text = f"📰 Источник: {current_source.capitalize() if current_source else 'Не выбран'}"
    keyboard = [
        [InlineKeyboardButton(text=source_text, callback_data="set_default_source")],
        [InlineKeyboardButton(text=f"🔢 Количество новостей: {current_count}", callback_data="set_news_count")],
        [InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

def get_count_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура для выбора количества новостей"""
    keyboard = []
    for count in [3, 5, 10, 15]:
        keyboard.append([InlineKeyboardButton(text=str(count), callback_data=f"count:{count}")])
    
    keyboard.append([InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_settings")])
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)