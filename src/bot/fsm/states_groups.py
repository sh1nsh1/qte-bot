from aiogram.fsm.state import State, StatesGroup


class UserState(StatesGroup):
    # None = unauthed
    settings = State()

    choose_db = State()
    custom_db = State()

    choose_model = State()

    choose_output_format = State()

    query = State()
    exec_query = State()
