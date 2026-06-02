from fastapi import FastAPI

from app.infrastructure.middleware.logger import LogMiddleware

middlewares_list = [LogMiddleware]


def include_middleware(app: FastAPI):
    for middleware in middlewares_list:
        app.add_middleware(middleware)
