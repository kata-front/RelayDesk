from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    db_user: str = "tickets"
    db_password: str = "tickets"
    db_host: str = "localhost"
    db_port: int = 5433
    db_test_port: int = 5435
    db_name: str = "tickets_db"

    redis_url: str = "redis://localhost:6379"

    amqp_url: str = "amqp://relay:relay@localhost:5672/"
    exchange_name: str = "ticket_events"
    ticket_events_exchange_key: str = "ticket.events"

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def sync_database_url(self) -> str:
        return f"postgresql+psycopg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def test_database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_test_port}/tickets_test_db"

    @property
    def test_sync_database_url(self) -> str:
        return f"postgresql+psycopg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_test_port}/tickets_test_db"


settings = Settings()
