import asyncio
import sys

import database.utils
from bot.bot import start_bot
from containers import Container
from logger import get_logger


async def main():
    logger = get_logger("main", 10)
    logger.info("qte-bot startup")
    container = Container()
    container.wire(
        modules=[
            "database.utils",
            "bot.bot",
            "bot.routers.settings",
            "bot.routers.queries",
            # "database.pool_manager",
            # "logger",
            "services.deepseek_client",
            # "services.output_service",
        ]
    )
    await database.utils.check_databases()
    await start_bot()


if __name__ == "__main__":
    asyncio.run(main())
