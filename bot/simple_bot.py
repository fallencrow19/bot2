import logging
from aiogram import Bot, Dispatcher, executor, types
import os

# Настройка логирования
logging.basicConfig(level=logging.INFO)

# Токен бота
BOT_TOKEN = "8797801774:AAFDWzl875K6ZJ0HO4jOsvEpYrvtOrEgUIg"

# Инициализация
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

@dp.message_handler(commands=['start'])
async def start(message: types.Message):
    await message.reply("✅ Бот работает! ID: " + str(message.from_user.id))

@dp.message_handler(commands=['help'])
async def help(message: types.Message):
    await message.reply("Доступные команды:\n/start\n/help\n/test")

@dp.message_handler(commands=['test'])
async def test(message: types.Message):
    await message.reply("✅ Тест прошел успешно!")

@dp.message_handler()
async def echo(message: types.Message):
    await message.reply(f"Вы написали: {message.text}")

if __name__ == '__main__':
    print("Бот запускается...")
    print(f"Токен: {BOT_TOKEN}")
    executor.start_polling(dp, skip_updates=True)