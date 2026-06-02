from collections.abc import Awaitable, Callable
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware


class LogMiddleware(BaseHTTPMiddleware):
    """Middleware для логов"""

    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
        if not request.url.path.startswith('/api/'):
            return await call_next(request)

        request_id = str(uuid4())
        start_time = perf_counter()

        response = await call_next(request)

        process_time = (perf_counter() - start_time) * 1000

        result_str = f'#{request_id} | {request.method} {request.url.path} | {response.status_code} | {process_time:.2f} ms'

        response.headers['X-Process-Time'] = str(process_time)
        response.headers['X-Request-ID'] = request_id

        if response.status_code >= 400:
            logger.error(result_str)
        else:
            logger.info(result_str)

        return response
