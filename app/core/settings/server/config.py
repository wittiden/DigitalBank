from pydantic_settings import BaseSettings, SettingsConfigDict


class ServerSettings(BaseSettings):
    """Класс для хранения настроек сервера"""

    SERVER_HOST: str
    SERVER_PORT: int
    SERVER_WORKERS: int
    SERVER_WORKER_CLASS: str
    SERVER_RELOAD: bool

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='UTF-8', extra='ignore')
