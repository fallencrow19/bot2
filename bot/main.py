import logging
from aiogram import Bot, Dispatcher, executor, types
from aiogram.contrib.middlewares.logging import LoggingMiddleware
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import os
import asyncio
from datetime import datetime

from database.session import SessionLocal
from database.crud import UserCRUD, SourceCRUD, SubscriptionCRUD, HeadlineCRUD
from bot.utils.config import NEWS_SOURCES

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Получаем токен из переменных окружения
BOT_TOKEN = os.getenv("BOT_TOKEN", "8797801774:AAFDWzl875K6ZJ0HO4jOsvEpYrvtOrEgUIg")

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN, parse_mode=types.ParseMode.HTML)
dp = Dispatcher(bot)
dp.middleware.setup(LoggingMiddleware())

# Команда /start
@dp.message_handler(commands=['start'])
async def start_command(message: types.Message):
    # Сохраняем пользователя в БД
    db = SessionLocal()
    try:
        UserCRUD.get_or_create(
            db,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )
    finally:
        db.close()
    
    await message.reply(
        f"👋 Добро пожаловать, {message.from_user.first_name}!\n\n"
        "🔬 <b>News from Umbrella</b> - ваш источник новостей о вирусологии и фармацевтике.\n\n"
        "Я буду присылать вам последние новости из выбранных источников.\n\n"
        "📋 <b>Доступные команды:</b>\n"
        "/sources - список всех источников\n"
        "/subscribe - подписаться на источник\n"
        "/unsubscribe - отписаться от источника\n"
        "/my_sources - мои подписки\n"
        "/help - помощь"
    )

# Команда /help
@dp.message_handler(commands=['help'])
async def help_command(message: types.Message):
    await message.reply(
        "📚 <b>Справка по командам:</b>\n\n"
        "/sources - показать все доступные источники новостей\n"
        "/subscribe <номер> - подписаться на источник (например: /subscribe 1)\n"
        "/unsubscribe <номер> - отписаться от источника\n"
        "/my_sources - показать ваши подписки\n"
        "/start - начать работу с ботом\n"
        "/help - показать эту справку\n\n"
        "🔔 Новости будут приходить автоматически каждые 5 минут"
    )

# Команда /sources
@dp.message_handler(commands=['sources'])
async def sources_command(message: types.Message):
    db = SessionLocal()
    try:
        sources = SourceCRUD.get_active_sources(db)
        
        if not sources:
            await message.reply("😕 Источники временно недоступны")
            return
        
        text = "📰 <b>Доступные источники новостей:</b>\n\n"
        
        for i, source in enumerate(sources, 1):
            text += f"{source.icon} <b>{i}. {source.name}</b>\n"
            text += f"   └ Тип: {source.type}\n"
            text += f"   └ Чтобы подписаться: /subscribe {i}\n\n"
        
        await message.reply(text)
    finally:
        db.close()

# Команда /subscribe
@dp.message_handler(commands=['subscribe'])
async def subscribe_command(message: types.Message):
    args = message.get_args()
    
    if not args:
        await message.reply(
            "❌ Укажите номер источника\n"
            "Пример: /subscribe 1\n\n"
            "Список источников: /sources"
        )
        return
    
    db = SessionLocal()
    try:
        # Получаем все источники
        sources = SourceCRUD.get_active_sources(db)
        
        try:
            source_index = int(args) - 1
            if source_index < 0 or source_index >= len(sources):
                raise ValueError
        except:
            await message.reply("❌ Неправильный номер источника")
            return
        
        source = sources[source_index]
        
        # Получаем или создаем пользователя
        user = UserCRUD.get_or_create(
            db,
            telegram_id=message.from_user.id,
            username=message.from_user.username
        )
        
        # Подписываем
        SubscriptionCRUD.subscribe(db, user.id, source.id)
        
        await message.reply(
            f"✅ Вы подписались на источник:\n"
            f"{source.icon} <b>{source.name}</b>\n\n"
            f"Теперь вы будете получать новости оттуда!"
        )
    finally:
        db.close()

# Команда /unsubscribe
@dp.message_handler(commands=['unsubscribe'])
async def unsubscribe_command(message: types.Message):
    args = message.get_args()
    
    if not args:
        await message.reply(
            "❌ Укажите номер источника\n"
            "Пример: /unsubscribe 1\n\n"
            "Ваши подписки: /my_sources"
        )
        return
    
    db = SessionLocal()
    try:
        # Получаем пользователя
        user = UserCRUD.get_by_telegram_id(db, message.from_user.id)
        if not user:
            await message.reply("❌ Сначала используйте /start")
            return
        
        # Получаем подписки пользователя
        subscriptions = SubscriptionCRUD.get_user_subscriptions(db, user.id)
        
        if not subscriptions:
            await message.reply("📭 У вас нет активных подписок")
            return
        
        try:
            sub_index = int(args) - 1
            if sub_index < 0 or sub_index >= len(subscriptions):
                raise ValueError
        except:
            await message.reply("❌ Неправильный номер подписки")
            return
        
        subscription = subscriptions[sub_index]
        
        # Отписываем
        SubscriptionCRUD.unsubscribe(db, user.id, subscription.source.id)
        
        await message.reply(
            f"✅ Вы отписались от источника:\n"
            f"{subscription.source.icon} <b>{subscription.source.name}</b>"
        )
    finally:
        db.close()

# Команда /my_sources
@dp.message_handler(commands=['my_sources'])
async def my_sources_command(message: types.Message):
    db = SessionLocal()
    try:
        # Получаем пользователя
        user = UserCRUD.get_by_telegram_id(db, message.from_user.id)
        if not user:
            await message.reply("❌ Сначала используйте /start")
            return
        
        # Получаем подписки
        subscriptions = SubscriptionCRUD.get_user_subscriptions(db, user.id)
        
        if not subscriptions:
            await message.reply(
                "📭 У вас пока нет подписок\n\n"
                "Посмотрите доступные источники: /sources"
            )
            return
        
        text = "📋 <b>Ваши подписки:</b>\n\n"
        
        for i, sub in enumerate(subscriptions, 1):
            source = sub.source
            last_check = "никогда"
            if source.last_checked:
                last_check = source.last_checked.strftime("%d.%m.%Y %H:%M")
            
            text += f"{source.icon} <b>{i}. {source.name}</b>\n"
            text += f"   └ Последняя проверка: {last_check}\n"
            text += f"   └ Отписаться: /unsubscribe {i}\n\n"
        
        await message.reply(text)
    finally:
        db.close()

# Функция для отправки новостей подписчикам
async def send_news_to_subscribers():
    """Отправляет новые новости всем подписчикам"""
    while True:
        try:
            db = SessionLocal()
            
            # Получаем неотправленные новости
            unsent_headlines = HeadlineCRUD.get_unsent(db, limit=20)
            
            for headline in unsent_headlines:
                # Находим всех подписчиков этого источника
                source = headline.source
                subscriptions = db.query(Subscription).filter(
                    Subscription.source_id == source.id,
                    Subscription.is_active == True
                ).all()
                
                for sub in subscriptions:
                    try:
                        # Формируем сообщение
                        caption = f"<b>{headline.title}</b>\n\n"
                        caption += f"📰 Источник: {source.icon} {source.name}\n"
                        caption += f"📅 {headline.published_at.strftime('%d.%m.%Y %H:%M')}\n\n"
                        caption += f"🔗 <a href='{headline.url}'>Читать полностью</a>"
                        
                        # Отправляем с изображением, если есть
                        if headline.image_url:
                            try:
                                await bot.send_photo(
                                    chat_id=sub.user.telegram_id,
                                    photo=headline.image_url,
                                    caption=caption
                                )
                            except:
                                # Если не получилось с фото, отправляем без фото
                                await bot.send_message(
                                    chat_id=sub.user.telegram_id,
                                    text=caption
                                )
                        else:
                            await bot.send_message(
                                chat_id=sub.user.telegram_id,
                                text=caption
                            )
                        
                        logger.info(f"Sent news to user {sub.user.telegram_id}")
                        
                        # Небольшая задержка между отправками
                        await asyncio.sleep(0.5)
                        
                    except Exception as e:
                        logger.error(f"Error sending to user {sub.user.telegram_id}: {e}")
                
                # Отмечаем новость как отправленную
                HeadlineCRUD.mark_as_sent(db, headline.id)
            
            db.close()
            
            # Проверяем новые новости каждые 30 секунд
            await asyncio.sleep(30)
            
        except Exception as e:
            logger.error(f"Error in send_news_to_subscribers: {e}")
            await asyncio.sleep(60)

# Запуск бота
if __name__ == '__main__':
    # Запускаем фоновую задачу для отправки новостей
    loop = asyncio.get_event_loop()
    loop.create_task(send_news_to_subscribers())
    
    # Запускаем бота
    executor.start_polling(dp, skip_updates=True)