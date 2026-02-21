from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import computed_field
from pydantic_core import MultiHostUrl


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    PROJECT_NAME: str
    VERSION: str

    DB_SCHEME: str
    DB_USER: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int
    DB_NAME: str

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int

    FIRST_ADMIN_USERNAME: str
    FIRST_ADMIN_PHONE: str
    FIRST_ADMIN_EMAIL: str
    FIRST_ADMIN_PASSWORD: str

    BOT_API_SECRET: str
    CAKTO_WEBHOOK_SECRET: str

    CAKTO_BASE_URL: str
    CAKTO_CLIENT_ID: str
    CAKTO_CLIENT_SECRET: str

    CORS_ORIGINS: list[str] = ["*"]

    ADMIN_EXPIRATION_DAYS: int

    @computed_field
    @property
    def database_url(self) -> str:
        return str(
            MultiHostUrl.build(
                scheme=self.DB_SCHEME,
                username=self.DB_USER,
                password=self.DB_PASSWORD,
                host=self.DB_HOST,
                port=self.DB_PORT,
                path=self.DB_NAME,
            )
        )


settings = Settings()  # type: ignore
