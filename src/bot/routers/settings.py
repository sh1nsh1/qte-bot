from logging import Logger

from aiogram import F, Router
from aiogram.filters.command import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message
from dependency_injector.providers import Factory
from dependency_injector.wiring import Provider, inject

from bot import keyboards as kb
from bot.bot import bot
from bot.fsm.states_groups import UserState
from containers import Container
from database import utils

r = Router()


# S E T T I N G S
@r.message(Command("settings"))
@inject
async def settings_command(
    message: Message,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Меню настроек
    """
    logger = logger_provider(name=f"[{__name__}] settings_command")

    data = await state.get_data()
    await message.answer(
        get_current_settings_text(data),
        reply_markup=kb.settings_menu_kb(),
    )
    await state.set_state(UserState.settings)
    logger.info(f"set state [{await state.get_state()}]")


# C A N C E L
@r.callback_query(F.data == "cancel")
@inject
async def cancel(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    logger = logger_provider(name=f"[{__name__}] cancel")
    await state.set_state(UserState.settings)
    await replace_message_with_settigs(cb, state)
    logger.info(f"set state [{await state.get_state()}]")
    logger.info(await state.get_data())
    await cb.answer()


@r.callback_query(F.data == "close")
@inject
async def close(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    logger = logger_provider(name=f"[{__name__}] close")
    await cb.answer()
    await delete_message_from_callback(cb)
    await state.set_state()
    logger.info(f"set state [{await state.get_state()}]")


# S E T T I N G S    D B
@r.callback_query(F.data == "choose_db", UserState.settings)
@inject
async def choose_db(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Меню выбора базы данных
    """
    logger = logger_provider(name=f"[{__name__}] choose_db")
    await replace_message_with(cb, "Выберите базу данных", kb.db_menu_kb())

    await state.set_state(UserState.choose_db)
    logger.info(f"set state [{await state.get_state()}]")
    await cb.answer()


@r.callback_query(
    F.data.in_({"video_snapshots", "airtravel"}),
    UserState.choose_db,
)
@inject
async def set_selected_db(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Установить выбранную базу данных
    """
    logger = logger_provider(name=f"[{__name__}] set_selected_db")

    await replace_message_with(cb, f"Выбрана база данных: {cb.data}")

    db_url = utils.demo_dsn
    await state.update_data(
        {
            "db_url": db_url,
        }
    )
    await state.set_state(UserState.settings)
    logger.info(await state.get_data())
    await state.update_data({"db": cb.data})
    await send_settings(cb, state)
    await cb.answer()


@r.callback_query(
    F.data == "custom",
    UserState.choose_db,
)
@inject
async def ask_custom_db(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Спросить у пользователя URL его БД
    """
    logger = logger_provider(name=f"[{__name__}] ask_custom_db")

    await replace_message_with(cb, "Введите url базы данных", kb.custom_db_menu_kb())
    logger.info(cb.data)

    await state.set_state(UserState.custom_db)
    logger.info(f"set state [{await state.get_state()}]")
    await cb.answer()


@r.message(UserState.custom_db)
@inject
async def set_custom_db(
    message: Message,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Установить пользовательскую базу данных
    """
    logger = logger_provider(name=f"[{__name__}] set_custom_db")
    logger.info(message.text)
    await replace_message_with(message, f"Выбрана база данных url:\n{message.text}")

    await state.update_data(
        {
            "db_url": message.text,
        }
    )
    await send_settings(message, state)
    logger.info(f"set state [{await state.get_state()}]")
    logger.info(await state.get_data())


# S E T T I N G S    M O D E L
@r.callback_query(F.data == "choose_model", UserState.settings)
@inject
async def choose_model(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Меню выбора модели
    """
    logger = logger_provider(name=f"[{__name__}] choose_model", level=20)
    await replace_message_with(cb, "Выберите модель", kb.model_menu_kb())
    logger.info(cb.data)
    logger.info(cb.inline_message_id)

    await state.set_state(UserState.choose_model)
    logger.info(f"set state [{await state.get_state()}]")
    await cb.answer()


@r.callback_query(UserState.choose_model)
@inject
async def set_model(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """ """
    logger = logger_provider(name=f"[{__name__}] set_model")

    await replace_message_with(cb, f"Выбрана модель: {cb.data}")
    await state.update_data(
        {
            "model": cb.data,
        }
    )

    logger.info(f"set state [{await state.get_state()}]")
    await send_settings(cb, state)
    await cb.answer()
    logger.info(await state.get_data())


# S E T T I N G S    O U T P U T    F O R M A T
@r.callback_query(F.data == "choose_output_format", UserState.settings)
@inject
async def choose_output_format(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Меню выбора формата вывода
    """
    logger = logger_provider(name=f"[{__name__}] choose_output_format")
    await replace_message_with(cb, "Выберете формат вывода", kb.output_format_menu_kb())

    await state.set_state(UserState.choose_output_format)
    logger.info(f"set state [{await state.get_state()}]")
    await cb.answer()


@r.callback_query(UserState.choose_output_format)
@inject
async def set_output_format(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    """
    Установка формата вывода
    """
    logger = logger_provider(name=f"[{__name__}] set_output_format")

    await replace_message_with(cb, f"Выбран формат вывода {cb.data}")
    await state.update_data({"output_format": cb.data})

    await send_settings(cb, state)
    logger.info(f"set state [{await state.get_state()}]")

    await cb.answer()
    logger.info(await state.get_data())


async def send_settings(
    cb_or_msg: CallbackQuery | Message,
    state: FSMContext,
):
    await bot.send_message(
        cb_or_msg.from_user.id if isinstance(cb_or_msg, CallbackQuery) else cb_or_msg.chat.id,
        get_current_settings_text(await state.get_data()),
        reply_markup=kb.settings_menu_kb(),
    )
    await state.set_state(UserState.settings)


async def delete_message_from_callback(
    cb: CallbackQuery,
):
    await bot.delete_message(
        chat_id=cb.from_user.id,
        message_id=cb.message.message_id if cb.message else 0,
    )


async def replace_message_with(
    cb_or_msg: CallbackQuery | Message,
    text: str,
    reply_markup: InlineKeyboardMarkup | None = None,
):
    if isinstance(cb_or_msg, CallbackQuery) and cb_or_msg.message:
        chat_id = cb_or_msg.from_user.id
        msg_id = cb_or_msg.message.message_id
    elif isinstance(cb_or_msg, Message):
        chat_id = cb_or_msg.chat.id
        msg_id = cb_or_msg.message_id
    await bot.edit_message_text(chat_id=chat_id, message_id=msg_id, text=text, reply_markup=reply_markup)


@inject
async def replace_message_with_settigs(
    cb: CallbackQuery,
    state: FSMContext,
    logger_provider: Factory[Logger] = Provider[Container.logger],
):
    logger = logger_provider(name=f"[{__name__}] replace_message_with_settigs")
    text = get_current_settings_text(await state.get_data())
    await replace_message_with(cb, text, kb.settings_menu_kb())


def get_current_settings_text(data: dict) -> str:
    db = data.get("db", "N/A")
    model = data.get("model", "N/A")
    output_format = data.get("output_format", "N/A")
    return f"⚙️ Текущие настройки ⚙️\nБаза данных: {db}\nМодель: {model}\nФормат вывода: {output_format}"
