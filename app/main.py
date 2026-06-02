import sys
from contextlib import asynccontextmanager

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI
from loguru import logger
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.api.v1.routers import include_routers
from app.common.exceptions.exceptions import RouterError
from app.common.exceptions.handler import app_exception_handler
from app.core.settings.cors.config import MiddlewareConfig
from app.core.settings.cors.middleware import setup_cors
from app.core.settings.limits.limiter import limiter
from app.core.settings.logger import add_logger
from app.core.settings.server.adapters import GunicornAdapter, UvicornAdapter
from app.core.settings.server.config import ServerSettings
from app.di.container import async_container
from app.infrastructure.middleware.middlewares import include_middleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    if '--gunicorn' in sys.argv:
        server = 'gunicorn'

    elif '--uvicorn' in sys.argv:
        server = 'uvicorn'
    else:
        server = 'unknown'

    logger.info(f'Application start on {server} server')

    yield

    logger.info('Application end')


def main() -> None:
    add_logger()

    app = FastAPI(lifespan=lifespan)
    app.add_exception_handler(RouterError, app_exception_handler)
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore
    setup_dishka(async_container, app)
    include_routers(app)

    cors_settings = MiddlewareConfig()
    setup_cors(app, cors_settings)
    app.add_middleware(SlowAPIMiddleware)
    include_middleware(app)

    config = ServerSettings()

    if '--gunicorn' in sys.argv:
        adapter = GunicornAdapter(config)
        adapter.run_server(app)

    elif '--uvicorn' in sys.argv:
        adapter = UvicornAdapter(config)
        adapter.run_server(app)
    else:
        logger.error('Не указан сервер для запуска')
        sys.exit(1)


if __name__ == '__main__':
    main()
