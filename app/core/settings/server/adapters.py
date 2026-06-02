import abc

import uvicorn
from fastapi import FastAPI

from app.core.settings.server.config import ServerSettings


class ServerAdapter(abc.ABC):
    """Адаптер для работы с сервером"""

    @abc.abstractmethod
    def generate_server_options(self, config: ServerSettings) -> dict:
        """Адаптер для формирования настроек сервера"""

    @abc.abstractmethod
    def run_server(self, application: FastAPI) -> None:
        """Адаптер для запуска сервера"""


class GunicornAdapter(ServerAdapter):
    """Адаптер для работы с gunicorn"""

    def __init__(self, config: ServerSettings) -> None:
        self._config = config

    def generate_server_options(self, config: ServerSettings) -> dict:
        return {
            'bind': f'{config.SERVER_HOST}:{config.SERVER_PORT}',
            'workers': config.SERVER_WORKERS,
            'worker_class': config.SERVER_WORKER_CLASS,
            'reload': config.SERVER_RELOAD,
            'timeout': config.SERVER_TIMEOUT,
            'accesslog': config.SERVER_GUNICORN_ACCESS_LOG,
        }

    def run_server(self, application: FastAPI) -> None:
        from gunicorn.app.base import BaseApplication

        class GunicornApplication(BaseApplication):
            """Класс для настройки запуска gunicorn"""

            def __init__(self, app: FastAPI, options: dict) -> None:
                self._app = app
                self._options = options

                super().__init__()

            def load(self) -> FastAPI:
                return self._app

            def load_config(self) -> None:
                for key, value in self._options.items():
                    if key in self.cfg.settings and value is not None:
                        self.cfg.set(key.lower(), value)

        GunicornApplication(application, self.generate_server_options(self._config)).run()


class UvicornAdapter(ServerAdapter):
    """Адаптер для работы с uvicorn"""

    def __init__(self, config: ServerSettings) -> None:
        self._config = config

    def generate_server_options(self, config: ServerSettings) -> dict:
        return {
            'host': config.SERVER_HOST,
            'port': config.SERVER_PORT,
            'reload': config.SERVER_RELOAD,
            'timeout_keep_alive': config.SERVER_TIMEOUT,
            'access_log': config.SERVER_UVICORN_ACCESS_LOG,
        }

    def run_server(self, application: FastAPI) -> None:
        uvicorn.run(application, **self.generate_server_options(self._config))
