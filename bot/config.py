import os

# Источники новостей с указанием типа и правил парсинга
NEWS_SOURCES = {
    "nature_virology": {
        "name": "Nature – Virology",
        "url": "https://www.nature.com/subjects/virology",
        "type": "web",
        "parser": "nature",
        "icon": "🔬"
    },
    "who_disease_outbreak": {
        "name": "WHO Disease Outbreak News",
        "url": "https://www.who.int/emergencies/disease-outbreak-news",
        "type": "web",
        "parser": "who",
        "icon": "🌍"
    },
    "fiercepharma": {
        "name": "FiercePharma",
        "url": "https://www.fiercepharma.com/",
        "type": "web",
        "parser": "fiercepharma",
        "icon": "💊"
    },
    "pharmjournal": {
        "name": "Фармжурнал",
        "url": "https://www.pharmjournal.ru/jour",
        "type": "web",
        "parser": "pharmjournal",
        "icon": "📰"
    }
}

# Токен бота
BOT_TOKEN = os.getenv("BOT_TOKEN", "8797801774:AAFDWzl875K6ZJ0HO4jOsvEpYrvtOrEgUIg")

# Настройки базы данных
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./newsbot.db")

# Интервал проверки новостей (в секундах)
NEWS_CHECK_INTERVAL = 300  # 5 минут