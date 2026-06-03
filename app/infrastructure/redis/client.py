import redis.asyncio as redis

from app.infrastructure.redis.config import RedisSettings


class RedisClient:
    """Класс для работы с клиентом redis"""

    def __init__(self, redis_settings: RedisSettings) -> None:
        self._redis_settings = redis_settings

    async def connect_db(self):
        return redis.Redis(
            self._redis_settings.redis_db_url,
            encoding='UTF-8',
            decode_responses=True,
        )
