from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    # PostgreSQL настройки
    postgres_db: str = "dimatech_db"
    postgres_user: str = "dimatech_user"
    postgres_password: str = "dimatech_pass"
    postgres_host: str = "localhost"
    postgres_port: int = 5432

    @property
    def database_url(self) -> str:
        """Строим DATABASE_URL из отдельных переменных PostgreSQL"""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:"
            f"{self.postgres_password}@{self.postgres_host}:"
            f"{self.postgres_port}/{self.postgres_db}"
        )

    # JWT
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Webhook
    webhook_secret_key: str = "gfdmhghif38yrf9ew0jkf32"

    # Логирование
    log_level: str = "INFO"

    # Приложение
    app_name: str = "Dimatech Backend API"
    debug: bool = False


settings = Settings()
