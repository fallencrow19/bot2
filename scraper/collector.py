import asyncio
from datetime import datetime
from database.session import SessionLocal
from database.crud import SourceCRUD, HeadlineCRUD
from scraper.parsers import get_parser
from bot.utils.config import NEWS_SOURCES, NEWS_CHECK_INTERVAL
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def collect_news():
    """Сбор новостей из всех источников"""
    db = SessionLocal()
    try:
        # Получаем все активные источники из БД
        sources = SourceCRUD.get_active_sources(db)
        logger.info(f"Found {len(sources)} active sources")
        
        for source in sources:
            logger.info(f"Processing source: {source.name}")
            
            # Получаем парсер для этого источника
            source_config = NEWS_SOURCES.get(source.code)
            if not source_config:
                logger.warning(f"No config for source {source.name}")
                continue
            
            parser = get_parser(source_config['parser'])
            
            try:
                # Парсим статьи
                articles = await parser.parse(source.url)
                logger.info(f"Found {len(articles)} articles from {source.name}")
                
                new_count = 0
                for article in articles:
                    # Проверяем, есть ли уже такая статья
                    existing = HeadlineCRUD.get_by_url(db, article['url'])
                    if not existing:
                        # Сохраняем новую статью
                        headline_data = {
                            'source_id': source.id,
                            'title': article['title'],
                            'url': article['url'],
                            'published_at': article['published_at'],
                            'image_url': article.get('image_url'),
                            'is_sent': False
                        }
                        HeadlineCRUD.create(db, headline_data)
                        new_count += 1
                        logger.info(f"New article: {article['title'][:50]}...")
                
                # Обновляем время последней проверки
                SourceCRUD.update_last_checked(db, source.id)
                logger.info(f"Added {new_count} new articles from {source.name}")
                
            except Exception as e:
                logger.error(f"Error parsing {source.name}: {e}")
    
    except Exception as e:
        logger.error(f"Error in collect_news: {e}")
    finally:
        db.close()

async def main():
    """Основная функция для периодического сбора"""
    # Инициализируем источники в БД при первом запуске
    db = SessionLocal()
    try:
        sources = SourceCRUD.get_active_sources(db)
        if not sources:
            logger.info("Initializing news sources...")
            for code, config in NEWS_SOURCES.items():
                SourceCRUD.create(
                    db,
                    code=code,
                    name=config['name'],
                    url=config['url'],
                    type=config['type'],
                    parser_type=config['parser'],
                    icon=config.get('icon', '📰')
                )
            logger.info(f"Added {len(NEWS_SOURCES)} sources")
    finally:
        db.close()
    
    while True:
        try:
            logger.info("Starting news collection...")
            await collect_news()
            logger.info("News collection completed")
            
            # Ждем указанный интервал до следующего сбора
            await asyncio.sleep(NEWS_CHECK_INTERVAL)
            
        except Exception as e:
            logger.error(f"Error in collection cycle: {e}")
            await asleep(60)

if __name__ == "__main__":
    asyncio.run(main())