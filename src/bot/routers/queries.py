from datetime import datetime
from logging import Logger

from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.filters.state import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message
from aiogram.utils.formatting import Text
from asyncpg import Record
from dependency_injector.providers import Factory
from dependency_injector.wiring import Provide, Provider, inject

from bot import answers
from bot import keyboards as kb
from bot.bot import bot
from bot.fsm.states_groups import UserState
from containers import Container
from database import utils
from database.pool_manager import PoolManager
from environment import env
from services.deepseek_client import DeepSeekClient
from services.output_service import OutputService

r = Router()


# T E S T I N G
@r.message(Command("test"))
@inject
async def test(
    message: Message,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    logger = logger_provider(name=f"[{__name__}] test")
    await message.answer(answers.test_query)
    await message.answer("Генирирую SQL...")

    ddl = await utils.get_ddl(utils.demo_dsn)
    llm_client = DeepSeekClient(env.llm.api_key, ddl)
    await state.update_data(db_url=utils.demo_dsn)
    sql = await llm_client.generate_and_validate("Сколько таблиц в базе данных?")
    await state.update_data(sql=sql)
    if sql:
        await message.answer(sql, reply_markup=kb.exec_menu_kb())
        await state.set_state(UserState.exec_query)
    else:
        await message.answer("Ошибка")


# Q U E R Y
@r.message(F.text, ~StateFilter(UserState))
@inject
async def get_query(
    message: Message,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    logger = logger_provider(name=f"[{__name__}] get_query")
    data = await state.get_data()

    if not ("db" in data or "db_url" in data):
        logger.warning(answers.no_db_selected)
        await message.answer(
            answers.no_db_selected,
        )
        return

    if "output_format" not in data.keys():
        logger.warning(answers.no_output_format_selected)
        await message.answer(
            answers.no_output_format_selected,
        )
        return
    logger.info(data)
    if "db" in data:
        dsn = utils.demo_dsn
    elif "db_url" in data:
        dsn = data["db_url"]

    logger.info(dsn)
    await message.answer("Генирирую SQL")
    ddl = await utils.get_ddl(dsn)
    client = DeepSeekClient(env.llm.api_key, ddl)
    sql = await client.generate_and_validate(message.text or "")
    await state.update_data(sql=sql)
    # logger.info(sql)
    if sql:
        await message.answer(sql, reply_markup=kb.exec_menu_kb())
        await state.set_state(UserState.exec_query)
        logger.info(f"set state [{await state.get_state()}]")

    else:
        await message.answer("Ошибка")


@r.callback_query(F.data == "exec", UserState.exec_query)
@inject
async def exec_query(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
    pool_manager: PoolManager = Provide["pool_manager"],
    output_service: OutputService = Provide["output_service"],
):
    logger = logger_provider(name=f"[{__name__}] exec_query")
    await bot.edit_message_reply_markup(
        chat_id=cb.from_user.id,
        message_id=cb.message.message_id if cb.message else None,
        reply_markup=None,
    )
    await cb.answer()

    await bot.send_message(cb.from_user.id, "Исполняю запрос...")
    data = await state.get_data()
    dsn = data["db_url"]
    pool = await pool_manager.get_pool(dsn)
    sql = data["sql"]
    if sql:
        async with pool.acquire() as conn:
            records: list[Record] = await conn.fetch(sql)

            if data["output_format"] == "text":
                output = output_service.as_text(records)
                if isinstance(output, Text):
                    await bot.send_message(cb.from_user.id, **output.as_kwargs())
            elif data["output_format"] == "csv":
                output = output_service.as_csv(records)
                await bot.send_document(
                    cb.from_user.id,
                    document=BufferedInputFile(
                        output,
                        filename=f"output_{datetime.now().isoformat()}.csv",
                    ),
                    caption=f"📊 Результат выполнения запроса: {len(records)} строк",
                )

    else:
        await bot.send_message(cb.from_user.id, "Нет SQL запроса")

    await state.update_data(prev_state=await state.get_state())
    await state.set_state()
    logger.info(f"set state [{await state.get_state()}]")


@r.callback_query(F.data == "no-exec")
@inject
async def cancel_execution(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    logger = logger_provider(name=f"[{__name__}] cancel_execution")
    await state.set_state()
    await bot.edit_message_reply_markup(
        chat_id=cb.from_user.id,
        message_id=cb.message.message_id if cb.message else None,
        reply_markup=None,
    )
    await cb.answer()
    logger.info(f"set state [{await state.get_state()}]")
    logger.info(await state.get_data())
