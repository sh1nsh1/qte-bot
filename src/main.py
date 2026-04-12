import asyncio

from bot.bot import start_bot
from logger import get_logger


async def main():
    logger = get_logger("main")
    logger.info("qte-bot startup")
    await start_bot()


if __name__ == "__main__":
    asyncio.run(main())
