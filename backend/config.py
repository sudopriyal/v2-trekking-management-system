import os
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail
from dotenv import load_dotenv
from flask_caching import Cache

load_dotenv()

db = SQLAlchemy()
mail = Mail()
cache = Cache()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Email configuration
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.getenv("MAIL_USERNAME")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD")
    MAIL_DEFAULT_SENDER = os.getenv("MAIL_USERNAME")

    # Redis configuration
    CELERY_BROKER_URL = os.getenv(
        "REDIS_URL", "redis://localhost:6379/0"
    )

    CELERY_RESULT_BACKEND = os.getenv(
        "REDIS_URL", "redis://localhost:6379/0"
    )

    # Scheduling configuration
    CELERY_TIMEZONE = "Asia/Kolkata"

    # Redis caching configuration
    CACHE_TYPE = "RedisCache"
    CACHE_REDIS_URL = os.getenv(
        "REDIS_URL", "redis://localhost:6379/0"
    )
    CACHE_DEFAULT_TIMEOUT = 300
    CACHE_KEY_PREFIX = "tms:"