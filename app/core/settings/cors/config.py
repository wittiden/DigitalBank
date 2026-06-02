from pydantic_settings import BaseSettings, SettingsConfigDict


class MiddlewareConfig(BaseSettings):
    """Настройка доступа к api извне"""

    ALLOW_ORIGINS: str
    ALLOW_METHODS: str
    ALLOW_HEADERS: str

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='UTF-8', extra='ignore')
