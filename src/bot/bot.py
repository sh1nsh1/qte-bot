from logging import Logger

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.fsm.storage.redis import RedisStorage
from aiogram.types import Message
from dependency_injector.providers import Factory
from dependency_injector.wiring import Provider, inject

from bot import answers
from containers import Container
from database import utils
from database.utils import connection_pool
from environment import env
from logger import get_logger

logger = get_logger("bot", 20)

bot = Bot(env.bot.token)
redis_storage = RedisStorage.from_url(env.redis.url)
qte_pool = connection_pool(utils.qte_dsn)
dp = Dispatcher(storage=redis_storage)


# S T A R T
@dp.message(Command("start"))
@inject
async def start_command(
    message: Message,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Команда старт
    """
    logger = logger_provider(name=f"[{__name__}] start_command")
    logger.info(message.text)
    await message.answer(answers.start)


async def start_bot():
    logger.info("bot started")
    await bot.delete_webhook()

    from bot.routers.queries import r as queries_router  # noqa: E402
    from bot.routers.settings import r as settings_router  # noqa: E402

    dp.include_router(settings_router)
    dp.include_router(queries_router)

    await dp.start_polling(bot)
