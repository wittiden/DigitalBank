from slowapi import Limiter
from slowapi.util import get_remote_address

from app.infrastructure.redis.config import RedisSettings

redis_settings = RedisSettings()

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=redis_settings.redis_rate_limit_db_url,
    default_limits=['100/minute'],
    in_memory_fallback_enabled=True,
    in_memory_fallback=['100/minute'],
)
