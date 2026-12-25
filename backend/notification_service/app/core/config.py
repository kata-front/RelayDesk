from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    db_user: str = "notifications"
    db_password: str = "notifications"
    db_host: str = "localhost"
    db_port: int = 5434
    db_name: str = "notifications-db"

    rabbitmq_url: str = "amqp://relay:relay@localhost:5672/"
    ticket_events_exchange_key: str = "ticket.events"

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def sync_database_url(self) -> str:
        return f"postgresql+psycopg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"


settings = Settings()
