from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseEnv(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


class BotEnv(BaseEnv):
    token: str

    model_config = SettingsConfigDict(env_prefix="BOT_")


class PostgresEnv(BaseEnv):
    """Конфигурация базы данных PostgreSql"""

    drivername: str
    user: str
    password: str
    host: str
    port: int
    db: str

    model_config = SettingsConfigDict(env_prefix="POSTGRES_")


class DeepSeekEnv(BaseEnv):
    api_key: str

    model_config = SettingsConfigDict(env_prefix="DEEPSEEK_")


class RedisEnv(BaseEnv):
    """Конфигурация Redis"""

    url: str

    model_config = SettingsConfigDict(env_prefix="REDIS_")


# class RustFSEnv(BaseEnv):
#     volumes: str
#     address: str
#     console_address: str
#     console_enable: str
#     cors_allowed_origins: str
#     console_cors_allowed_origins: str
#     access_key: str
#     secret_key: str
#     bucket_name: str
#     model_config = SettingsConfigDict(env_prefix="RUSTFS_")


class Env:
    postgres: PostgresEnv = PostgresEnv()  # pyright: ignore[reportCallIssue]
    # s3: RustFSEnv = RustFSEnv()  # pyright: ignore[reportCallIssue]
    bot: BotEnv = BotEnv()  # pyright: ignore[reportCallIssue]
    llm: DeepSeekEnv = DeepSeekEnv()  # pyright: ignore[reportCallIssue]
    redis: RedisEnv = RedisEnv()  # pyright: ignore[reportCallIssue]


env = Env()
