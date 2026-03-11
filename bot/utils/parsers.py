import aiohttp
from bs4 import BeautifulSoup
from typing import List, Tuple, Optional
from datetime import datetime
from bot.config import REQUEST_TIMEOUT, USER_AGENT
import logging

logger = logging.getLogger(__name__)

class BaseParser:
    def __init__(self, source_name: str, base_url: str):
        self.source_name = source_name
        self.base_url = base_url
    
    async def fetch_html(self, url: str) -> Optional[str]:
        """Загружает HTML страницы"""
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(
                    url, 
                    headers={'User-Agent': USER_AGENT},
                    timeout=REQUEST_TIMEOUT
                ) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        logger.error(f"Ошибка загрузки {url}: статус {response.status}")
                        return None
            except Exception as e:
                logger.error(f"Ошибка при загрузке {url}: {e}")
                return None
    
    async def parse(self) -> List[Tuple[str, str, datetime]]:
        """Возвращает список кортежей (заголовок, ссылка, дата публикации)"""
        raise NotImplementedError

class BloombergParser(BaseParser):
    async def parse(self) -> List[Tuple[str, str, datetime]]:
        html = await self.fetch_html(self.base_url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        headlines = []
        
        # Поиск статей на Bloomberg
        for article in soup.select('article'):
            title_elem = article.select_one('h3 a')
            if title_elem:
                title = title_elem.text.strip()
                link = title_elem.get('href')
                if link and not link.startswith('http'):
                    link = 'https://www.bloomberg.com' + link
                
                # Парсим дату, если есть
                time_elem = article.select_one('time')
                pub_date = datetime.now()
                if time_elem and time_elem.get('datetime'):
                    try:
                        pub_date = datetime.fromisoformat(time_elem['datetime'].replace('Z', '+00:00'))
                    except:
                        pass
                
                headlines.append((title, link, pub_date))
        
        return headlines[:10]

class KommersantParser(BaseParser):
    async def parse(self) -> List[Tuple[str, str, datetime]]:
        html = await self.fetch_html(self.base_url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        headlines = []
        
        # Поиск статей на Коммерсантъ
        for article in soup.select('.uho__rubric__rubric-lenta__item'):
            title_elem = article.select_one('.uho__rubric__rubric-lenta__item-title a')
            if title_elem:
                title = title_elem.text.strip()
                link = title_elem.get('href')
                if link and not link.startswith('http'):
                    link = 'https://www.kommersant.ru' + link
                
                time_elem = article.select_one('.uho__rubric__rubric-lenta__item-time')
                pub_date = datetime.now()
                if time_elem:
                    try:
                        # Парсим время в формате "12:34"
                        time_str = time_elem.text.strip()
                        today = datetime.now().date()
                        hour, minute = map(int, time_str.split(':'))
                        pub_date = datetime.combine(today, datetime.min.time().replace(hour=hour, minute=minute))
                    except:
                        pass
                
                headlines.append((title, link, pub_date))
        
        return headlines[:10]

class ReutersParser(BaseParser):
    async def parse(self) -> List[Tuple[str, str, datetime]]:
        html = await self.fetch_html(self.base_url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        headlines = []
        
        # Поиск статей на Reuters
        for article in soup.select('[data-testid="StoryCard"]'):
            title_elem = article.select_one('a[data-testid="Heading"]')
            if title_elem:
                title = title_elem.text.strip()
                link = title_elem.get('href')
                if link and not link.startswith('http'):
                    link = 'https://www.reuters.com' + link
                
                time_elem = article.select_one('time')
                pub_date = datetime.now()
                if time_elem and time_elem.get('datetime'):
                    try:
                        pub_date = datetime.fromisoformat(time_elem['datetime'].replace('Z', '+00:00'))
                    except:
                        pass
                
                headlines.append((title, link, pub_date))
        
        return headlines[:10]

class RBCParser(BaseParser):
    async def parse(self) -> List[Tuple[str, str, datetime]]:
        html = await self.fetch_html(self.base_url)
        if not html:
            return []
        
        soup = BeautifulSoup(html, 'html.parser')
        headlines = []
        
        # Поиск статей на РБК
        for article in soup.select('.js-news-feed-item'):
            title_elem = article.select_one('.item__title')
            if title_elem:
                title = title_elem.text.strip()
                link_elem = article.select_one('a.item__link')
                link = link_elem.get('href') if link_elem else ''
                if link and not link.startswith('http'):
                    link = 'https://www.rbc.ru' + link
                
                time_elem = article.select_one('.item__category')
                pub_date = datetime.now()
                
                headlines.append((title, link, pub_date))
        
        return headlines[:10]

def get_parser(source_name: str, url: str) -> BaseParser:
    """Возвращает соответствующий парсер для источника"""
    parsers = {
        'bloomberg': BloombergParser,
        'kommersant': KommersantParser,
        'reuters': ReutersParser,
        'rbc': RBCParser
    }
    
    parser_class = parsers.get(source_name.lower())
    if parser_class:
        return parser_class(source_name, url)
    return BaseParser(source_name, url)