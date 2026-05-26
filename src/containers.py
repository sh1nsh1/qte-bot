from collections.abc import Callable
from logging import Logger
from typing import Literal

from dependency_injector import providers
from dependency_injector.containers import DeclarativeContainer

from database.pool_manager import PoolManager
from logger import get_logger
from services.output_service import OutputService


class Container(DeclarativeContainer):
    @staticmethod
    def logger_for(c: Callable, level: Literal[10, 20, 30, 40, 50] = 20):
        return providers.Factory(get_logger, name=f"{c.__module__}.{c.__name__}", level=level)

    logger = providers.Factory(get_logger, name="logger", level=20)

    pool_manager = providers.Singleton(
        PoolManager,
        logger=logger_for(PoolManager),
    )
    output_service = providers.Singleton(
        OutputService,
        logger=logger_for(OutputService),
    )


# container = Container()
