from sqlalchemy.orm import Session
from database.models import User, Source, Headline, Subscription
from datetime import datetime
from typing import List, Optional

class UserCRUD:
    @staticmethod
    def get_or_create(db: Session, telegram_id: int, username: str = None, first_name: str = None, last_name: str = None):
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name,
                last_name=last_name
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        return user
    
    @staticmethod
    def get_by_telegram_id(db: Session, telegram_id: int):
        return db.query(User).filter(User.telegram_id == telegram_id).first()

class SourceCRUD:
    @staticmethod
    def get_active_sources(db: Session) -> List[Source]:
        """Получить все активные источники"""
        return db.query(Source).filter(Source.is_active == True).all()
    
    @staticmethod
    def get_by_id(db: Session, source_id: int):
        return db.query(Source).filter(Source.id == source_id).first()
    
    @staticmethod
    def create(db: Session, name: str, url: str, type: str):
        source = Source(
            name=name,
            url=url,
            type=type,
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.add(source)
        db.commit()
        db.refresh(source)
        return source
    
    @staticmethod
    def update_last_checked(db: Session, source_id: int):
        source = db.query(Source).filter(Source.id == source_id).first()
        if source:
            source.last_checked = datetime.utcnow()
            db.commit()
            return source
        return None

class HeadlineCRUD:
    @staticmethod
    def get_by_url(db: Session, url: str) -> Optional[Headline]:
        """Получить заголовок по URL"""
        return db.query(Headline).filter(Headline.url == url).first()
    
    @staticmethod
    def create(db: Session, data: dict) -> Headline:
        """Создать новый заголовок"""
        headline = Headline(**data)
        db.add(headline)
        db.commit()
        db.refresh(headline)
        return headline
    
    @staticmethod
    def get_unsent(db: Session, limit: int = 10) -> List[Headline]:
        """Получить неотправленные заголовки"""
        return db.query(Headline).filter(Headline.is_sent == False).limit(limit).all()
    
    @staticmethod
    def mark_as_sent(db: Session, headline_id: int):
        """Отметить заголовок как отправленный"""
        headline = db.query(Headline).filter(Headline.id == headline_id).first()
        if headline:
            headline.is_sent = True
            db.commit()
            return headline
        return None

class SubscriptionCRUD:
    @staticmethod
    def get_user_subscriptions(db: Session, user_id: int) -> List[Subscription]:
        """Получить подписки пользователя"""
        return db.query(Subscription).filter(
            Subscription.user_id == user_id,
            Subscription.is_active == True
        ).all()
    
    @staticmethod
    def subscribe(db: Session, user_id: int, source_id: int):
        """Подписать пользователя на источник"""
        # Проверяем, существует ли уже такая подписка
        subscription = db.query(Subscription).filter(
            Subscription.user_id == user_id,
            Subscription.source_id == source_id
        ).first()
        
        if subscription:
            # Если существует, активируем её
            subscription.is_active = True
        else:
            # Если нет, создаем новую
            subscription = Subscription(
                user_id=user_id,
                source_id=source_id,
                is_active=True
            )
            db.add(subscription)
        
        db.commit()
        db.refresh(subscription)
        return subscription
    
    @staticmethod
    def unsubscribe(db: Session, user_id: int, source_id: int):
        """Отписать пользователя от источника"""
        subscription = db.query(Subscription).filter(
            Subscription.user_id == user_id,
            Subscription.source_id == source_id,
            Subscription.is_active == True
        ).first()
        
        if subscription:
            subscription.is_active = False
            db.commit()
            return True
        return False