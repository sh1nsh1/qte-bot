from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message

from environment import env
from logger import get_logger

logger = get_logger("bot")

bot = Bot(env.bot.token)
dp = Dispatcher()


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        (
            "Привет я Query Translator and Executor Bot."
            "Я принимаю запросы к базе данных на естественном языке, "
            "преобразовываю их в SQL, исполняю и присылаю результат в указанном формате"
        )
    )


@dp.message(Command("settings"))
async def settings(message: Message):
    await message.answer("Настройки")


@dp.message()
async def query(message: Message):
    await message.answer(f"Вы сказали: {message.text}")


async def start_bot():
    logger.info("bot started")
    await bot.delete_webhook()
    await dp.start_polling(bot)
