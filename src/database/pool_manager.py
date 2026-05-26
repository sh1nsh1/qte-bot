import asyncio
import logging
from datetime import datetime

import asyncpg


class PoolManager:
    def __init__(
        self,
        logger: logging.Logger,
        pool_timeout: int = 300,
        idle_timeout: int = 300,
        max_pools: int = 50,
        min_pool_size: int = 1,
        max_pool_size: int = 50,
        cleanup_interval: int = 60,
    ):
        self.__pools: dict[str, dict] = {}
        self.__pool_timeout = pool_timeout
        self.__idle_timeout = idle_timeout
        self.__max_pools = max_pools
        self.__min_pool_size = min_pool_size
        self.__max_pool_size = max_pool_size
        self.__lock = asyncio.Lock()
        self.__cleanup_task: asyncio.Task | None = None
        self.__closed = False
        self.__logger = logger

    async def start(self):
        """Запускаем фоновую очистку"""
        if self.__cleanup_task is None:
            self.__cleanup_task = asyncio.create_task(self._cleanup_loop())

    async def get_pool(self, dsn: str) -> asyncpg.Pool:
        """Получить пул для DSN"""
        if self.__closed:
            raise RuntimeError("PoolManager is closed")

        async with self.__lock:
            if dsn in self.__pools:
                pool_info = self.__pools[dsn]
                pool = pool_info["pool"]

                if not pool.is_closing():
                    pool_info["last_used"] = datetime.now()
                    return pool
                else:
                    self.__logger.warning(f"Pool for {dsn} is closing, removing")
                    del self.__pools[dsn]

            if len(self.__pools) >= self.__max_pools:
                await self._evict_oldest_pool()

            pool = await self._create_pool(dsn)
            self.__pools[dsn] = {"pool": pool, "created_at": datetime.now(), "last_used": datetime.now(), "dsn": dsn}

            self.__logger.info(f"Created new pool for {dsn}, total pools: {len(self.__pools)}")
            return pool

    async def _create_pool(self, dsn: str) -> asyncpg.Pool:
        """Создаёт новый пул с настройками"""
        try:
            pool = await asyncpg.create_pool(
                dsn,
                min_size=self.__min_pool_size,
                max_size=self.__max_pool_size,
                timeout=self.__pool_timeout,
                command_timeout=60,
                max_inactive_connection_lifetime=300,
            )
            return pool
        except Exception as e:
            self.__logger.error(f"Failed to create pool for {dsn}: {e}")
            raise

    async def _evict_oldest_pool(self):
        if not self.__pools:
            return

        oldest_dsn = min(self.__pools.items(), key=lambda x: x[1]["last_used"])[0]

        pool_info = self.__pools[oldest_dsn]
        await pool_info["pool"].close()
        del self.__pools[oldest_dsn]
        self.__logger.info(
            f"Evicted pool for {oldest_dsn} (idle for {(datetime.now() - pool_info['last_used']).total_seconds():.0f}s)"
        )

    async def _cleanup_loop(self):
        """Фоновая очистка неиспользуемых пулов"""
        while not self.__closed:
            try:
                await asyncio.sleep(60)

                if self.__closed:
                    break

                async with self.__lock:
                    now = datetime.now()
                    to_remove = []

                    for dsn, info in self.__pools.items():
                        idle_seconds = (now - info["last_used"]).total_seconds()
                        if idle_seconds > self.__idle_timeout:
                            to_remove.append(dsn)
                            self.__logger.info(f"Pool for {dsn} idle for {idle_seconds:.0f}s, scheduling cleanup")

                    for dsn in to_remove:
                        pool_info = self.__pools[dsn]
                        await pool_info["pool"].close()
                        del self.__pools[dsn]
                        self.__logger.info(f"Cleaned up pool for {dsn}")

            except Exception as e:
                self.__logger.error(f"Error in cleanup loop: {e}", exc_info=True)

    async def close(self):
        """Закрываем все пулы и останавливаем cleanup"""
        self.__closed = True

        if self.__cleanup_task:
            self.__cleanup_task.cancel()
            try:
                await self.__cleanup_task
            except asyncio.CancelledError:
                pass

        async with self.__lock:
            for _, info in self.__pools.items():
                await info["pool"].close()
            self.__pools.clear()

        self.__logger.info("PoolManager closed")
