from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.settings.cors.config import MiddlewareConfig


def setup_cors(app: FastAPI, settings: MiddlewareConfig) -> None:
    app.add_middleware(
        CORSMiddleware, allow_origins=settings.ALLOW_ORIGINS.split(','), allow_methods=settings.ALLOW_METHODS.split(','), allow_headers=settings.ALLOW_HEADERS.split(',')
    )
