from pydantic_settings import BaseSettings
from typing import List, Optional, Union
import os
import json


class Settings(BaseSettings):
    # Информация о проекте
    PROJECT_NAME: str = "Lokkitc Sell"
    PROJECT_VERSION: str = "1.0.0"
    PROJECT_DESCRIPTION: str = "Virtual Goods Marketplace API"
    API_V1_STR: str = "/api/v1"
    
    # База данных
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/lokkitc_sell"
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "lokkitc_sell"
    DATABASE_USER: str = "user"
    DATABASE_PASSWORD: str = "password"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    
    # Безопасность
    SECRET_KEY: str = "your-super-secret-key-change-this-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"
    
    # CORS
    BACKEND_CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000", 
        "http://localhost:8080", 
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]
    
    # Окружение
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Логирование
    LOG_LEVEL: str = "INFO"
    
    # Ограничение скорости
    RATE_LIMIT_PER_MINUTE: int = 100
    
    # Хранилище файлов
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "lokkitc-sell"
    MINIO_SECURE: bool = False
    
    # Платежи
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    STRIPE_WEBHOOK_SECRET: Optional[str] = None
    
    # Электронная почта
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: str = "lokkitcdev@gmail.com"
    EMAILS_FROM_NAME: str = "Lokkitc Sell"
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # Мониторинг
    SENTRY_DSN: Optional[str] = None
    
    # API игр
    STEAM_API_KEY: Optional[str] = None

    @property
    def cors_origins(self) -> List[str]:
        if isinstance(self.BACKEND_CORS_ORIGINS, str):
            try:
                return json.loads(self.BACKEND_CORS_ORIGINS)
            except json.JSONDecodeError:
                # Если разбор не удался, разделить по запятой
                return [origin.strip() for origin in self.BACKEND_CORS_ORIGINS.split(",")]
        return self.BACKEND_CORS_ORIGINS

    class Config:
        env_file = ".env"
        case_sensitive = True


# Создание экземпляра настроек
settings = Settings()