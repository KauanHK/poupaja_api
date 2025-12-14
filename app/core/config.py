import os
from dotenv import load_dotenv

from pydantic_settings import BaseSettings

load_dotenv()


class _Settings(BaseSettings):

    DB_USER: str = os.getenv('DB_USER')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD')
    DB_HOST: str = os.getenv('DB_HOST')
    DB_PORT: str = os.getenv('DB_PORT')
    DB_NAME: str = os.getenv('DB_NAME')
    DATABASE_URL: str = os.getenv('DATABASE_URL')
    JWT_SECRET_KEY: str = os.getenv('JWT_SECRET_KEY')
    JWT_ALGORITHM: str = os.getenv('JWT_ALGORITHM')
    ACCESS_TOKEN_EXPIRE_MINUTES: str = os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES')
    FIRST_ADMIN_PASSWORD: str = os.getenv('FIRST_ADMIN_PASSWORD')

    class Config:
        env_file = ".env"


settings = _Settings()
