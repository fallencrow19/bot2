from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from database.session import get_db
from database.crud import UserCRUD, SourceCRUD, SubscriptionCRUD, HeadlineCRUD
from bot.keyboards.inline import get_sources_keyboard, get_subscriptions_keyboard
from bot.handlers.news import shorten_url
import asyncio
from datetime import datetime, timedelta

router = Router()

@router.message(Command("subscribe"))
async def cmd_subscribe(message: Message):
    """Обработчик команды /subscribe"""
    await show_subscription_menu(message)

async def show_subscription_menu(message: Message, edit: bool = False):
    """Показывает меню управления подписками"""
    async for db in get_db():
        user = await UserCRUD.get_or_create(db, message.chat.id)
        subscriptions = await SubscriptionCRUD.get_user_subscriptions(db, user.id)
    
    if subscriptions:
        keyboard = get_subscriptions_keyboard(subscriptions)
        text = "🔔 Ваши активные подписки:"
        if edit:
            await message.edit_text(text, reply_markup=keyboard)
        else:
            await message.answer(text, reply_markup=keyboard)
    else:
        text = "У вас нет активных подписок. Хотите подписаться на новости?"
        keyboard = types.InlineKeyboardMarkup(inline_keyboard=[
            [types.InlineKeyboardButton(text="➕ Добавить подписку", callback_data="add_subscription")],
            [types.InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu")]
        ])
        if edit:
            await message.edit_text(text, reply_markup=keyboard)
        else:
            await message.answer(text, reply_markup=keyboard)

@router.callback_query(lambda c: c.data == "manage_subscriptions")
async def callback_manage_subscriptions(callback: CallbackQuery):
    """Управление подписками"""
    await show_subscription_menu(callback.message, edit=True)
    await callback.answer()

@router.callback_query(lambda c: c.data == "add_subscription")
async def callback_add_subscription(callback: CallbackQuery):
    """Добавление новой подписки"""
    async for db in get_db():
        sources = await SourceCRUD.get_all(db)
    
    keyboard = get_sources_keyboard(sources, "subscribe")
    await callback.message.edit_text("Выберите источник для подписки:", reply_markup=keyboard)
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("subscribe:"))
async def callback_subscribe(callback: CallbackQuery):
    """Подписка на источник"""
    source_name = callback.data.split(":")[1]
    
    async for db in get_db():
        user = await UserCRUD.get_or_create(db, callback.from_user.id)
        source = await SourceCRUD.get_by_name(db, source_name)
        
        if source:
            await SubscriptionCRUD.add_subscription(db, user.id, source.id)
            await callback.answer(f"✅ Вы подписались на {source_name.capitalize()}")
        else:
            await callback.answer("❌ Источник не найден")
    
    # Возвращаемся к управлению подписками
    await show_subscription_menu(callback.message, edit=True)

@router.callback_query(lambda c: c.data.startswith("unsubscribe:"))
async def callback_unsubscribe(callback: CallbackQuery):
    """Отписка от источника"""
    source_name = callback.data.split(":")[1]
    
    async for db in get_db():
        user = await UserCRUD.get_or_create(db, callback.from_user.id)
        source = await SourceCRUD.get_by_name(db, source_name)
        
        if source:
            await SubscriptionCRUD.remove_subscription(db, user.id, source.id)
            await callback.answer(f"✅ Вы отписались от {source_name.capitalize()}")
        else:
            await callback.answer("❌ Источник не найден")
    
    # Обновляем список подписок
    await show_subscription_menu(callback.message, edit=True)

async def send_subscription_news(bot):
    """Фоновая задача для рассылки новостей подписчикам"""
    while True:
        await asyncio.sleep(60)  # Проверяем каждую минуту
        
        async for db in get_db():
            # Получаем всех пользователей с подписками
            from database.models import User, Subscription
            from sqlalchemy import select
            
            stmt = select(User).join(Subscription).where(Subscription.is_active == True).distinct()
            result = await db.execute(stmt)
            users = result.scalars().all()
            
            for user in users:
                subscriptions = await SubscriptionCRUD.get_user_subscriptions(db, user.id)
                
                for sub in subscriptions:
                    # Получаем последние новости за последние 30 минут
                    time_threshold = datetime.now() - timedelta(minutes=30)
                    from database.models import Headline
                    
                    stmt = select(Headline).where(
                        Headline.source_id == sub.source_id,
                        Headline.created_at >= time_threshold
                    ).order_by(Headline.created_at.desc())
                    
                    result = await db.execute(stmt)
                    new_headlines = result.scalars().all()
                    
                    if new_headlines:
                        response = f"🔔 Новые новости от {sub.source.name.capitalize()}:\n\n"
                        for headline in new_headlines[:5]:  # Не больше 5 за раз
                            short_url = shorten_url(headline.url)
                            response += f"• {headline.title}\n🔗 {short_url}\n\n"
                        
                        try:
                            await bot.send_message(user.telegram_id, response, disable_web_page_preview=True)
                        except Exception as e:
                            print(f"Ошибка отправки пользователю {user.telegram_id}: {e}")