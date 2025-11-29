import os
from dotenv import load_dotenv

from pydantic_settings import BaseSettings

load_dotenv()


class _Settings(BaseSettings):
    DATABASE_URL: str = os.environ['DATABASE_URL']
    JWT_SECRET_KEY: str = os.environ['JWT_SECRET_KEY']
    JWT_ALGORITHM: str = os.environ['JWT_ALGORITHM']
    ACCESS_TOKEN_EXPIRE_MINUTES: int = os.environ['ACCESS_TOKEN_EXPIRE_MINUTES']

    class Config:
        env_file = ".env"


settings = _Settings()
