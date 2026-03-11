import aiohttp
from bs4 import BeautifulSoup
import logging
from datetime import datetime
from typing import List, Dict, Optional
import re

logger = logging.getLogger(__name__)

class BaseParser:
    """Базовый класс для всех парсеров"""
    
    async def fetch_page(self, url: str) -> Optional[str]:
        """Получение HTML страницы"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        logger.error(f"Error fetching {url}: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Exception fetching {url}: {e}")
            return None
    
    async def parse(self, url: str) -> List[Dict]:
        """Парсинг страницы - должен быть переопределен в дочерних классах"""
        raise NotImplementedError

class NatureParser(BaseParser):
    """Парсер для Nature.com"""
    
    async def parse(self, url: str) -> List[Dict]:
        html = await self.fetch_page(url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        articles = []
        
        # Ищем статьи на странице
        for article in soup.find_all('article', class_='u-full-height')[:10]:
            try:
                title_elem = article.find('h3', class_='c-card__title')
                link_elem = article.find('a', class_='c-card__link')
                date_elem = article.find('time')
                img_elem = article.find('img', class_='c-card__image')
                
                if title_elem and link_elem:
                    title = title_elem.text.strip()
                    link = "https://www.nature.com" + link_elem.get('href', '')
                    
                    # Получаем дату
                    date = None
                    if date_elem and date_elem.get('datetime'):
                        date = datetime.fromisoformat(date_elem['datetime'].replace('Z', '+00:00'))
                    
                    # Получаем изображение
                    image = None
                    if img_elem and img_elem.get('src'):
                        image = img_elem['src']
                        if not image.startswith('http'):
                            image = "https://www.nature.com" + image
                    
                    articles.append({
                        'title': title,
                        'url': link,
                        'published_at': date or datetime.utcnow(),
                        'image_url': image,
                        'source_name': 'Nature – Virology'
                    })
            except Exception as e:
                logger.error(f"Error parsing Nature article: {e}")
        
        return articles

class WHOParser(BaseParser):
    """Парсер для WHO Disease Outbreak News"""
    
    async def parse(self, url: str) -> List[Dict]:
        html = await self.fetch_page(url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        articles = []
        
        # Ищем новости о вспышках заболеваний
        for item in soup.find_all('div', class_='list-view--item')[:10]:
            try:
                title_elem = item.find('h2', class_='title')
                link_elem = item.find('a')
                date_elem = item.find('span', class_='date')
                img_elem = item.find('img')
                
                if title_elem and link_elem:
                    title = title_elem.text.strip()
                    link = "https://www.who.int" + link_elem.get('href', '')
                    
                    date = None
                    if date_elem:
                        try:
                            date_str = date_elem.text.strip()
                            date = datetime.strptime(date_str, '%d %B %Y')
                        except:
                            date = datetime.utcnow()
                    
                    image = None
                    if img_elem and img_elem.get('src'):
                        image = img_elem['src']
                        if not image.startswith('http'):
                            image = "https://www.who.int" + image
                    
                    articles.append({
                        'title': title,
                        'url': link,
                        'published_at': date or datetime.utcnow(),
                        'image_url': image,
                        'source_name': 'WHO Disease Outbreak News'
                    })
            except Exception as e:
                logger.error(f"Error parsing WHO article: {e}")
        
        return articles

class FiercePharmaParser(BaseParser):
    """Парсер для FiercePharma"""
    
    async def parse(self, url: str) -> List[Dict]:
        html = await self.fetch_page(url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        articles = []
        
        # Ищем статьи на главной
        for article in soup.find_all('article')[:10]:
            try:
                title_elem = article.find('h2', class_='entry-title')
                link_elem = article.find('a', href=True)
                date_elem = article.find('time', class_='entry-date')
                img_elem = article.find('img', class_='attachment-large')
                
                if title_elem and link_elem:
                    title = title_elem.text.strip()
                    link = link_elem.get('href', '')
                    if not link.startswith('http'):
                        link = "https://www.fiercepharma.com" + link
                    
                    date = None
                    if date_elem and date_elem.get('datetime'):
                        date = datetime.fromisoformat(date_elem['datetime'].replace('Z', '+00:00'))
                    
                    image = None
                    if img_elem and img_elem.get('src'):
                        image = img_elem['src']
                    
                    articles.append({
                        'title': title,
                        'url': link,
                        'published_at': date or datetime.utcnow(),
                        'image_url': image,
                        'source_name': 'FiercePharma'
                    })
            except Exception as e:
                logger.error(f"Error parsing FiercePharma article: {e}")
        
        return articles

class PharmJournalParser(BaseParser):
    """Парсер для Фармжурнал"""
    
    async def parse(self, url: str) -> List[Dict]:
        html = await self.fetch_page(url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        articles = []
        
        # Ищем статьи на русском сайте
        for article in soup.find_all('div', class_='article-summary')[:10]:
            try:
                title_elem = article.find('h3', class_='title')
                link_elem = article.find('a', href=True)
                date_elem = article.find('div', class_='date')
                img_elem = article.find('img')
                
                if title_elem and link_elem:
                    title = title_elem.text.strip()
                    link = link_elem.get('href', '')
                    if not link.startswith('http'):
                        link = "https://www.pharmjournal.ru" + link
                    
                    date = None
                    if date_elem:
                        try:
                            date_str = date_elem.text.strip()
                            date = datetime.strptime(date_str, '%d.%m.%Y')
                        except:
                            date = datetime.utcnow()
                    
                    image = None
                    if img_elem and img_elem.get('src'):
                        image = img_elem['src']
                        if not image.startswith('http'):
                            image = "https://www.pharmjournal.ru" + image
                    
                    articles.append({
                        'title': title,
                        'url': link,
                        'published_at': date or datetime.utcnow(),
                        'image_url': image,
                        'source_name': 'Фармжурнал'
                    })
            except Exception as e:
                logger.error(f"Error parsing PharmJournal article: {e}")
        
        return articles

def get_parser(source_type: str) -> BaseParser:
    """Фабрика парсеров"""
    parsers = {
        'nature': NatureParser,
        'who': WHOParser,
        'fiercepharma': FiercePharmaParser,
        'pharmjournal': PharmJournalParser
    }
    
    parser_class = parsers.get(source_type, BaseParser)
    return parser_class()