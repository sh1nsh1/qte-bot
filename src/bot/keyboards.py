from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def settings_menu_kb():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="⛃ Выбрать базу данных",
                    callback_data="choose_db",
                )
            ],
            [
                InlineKeyboardButton(
                    text="🤖 Выбрать модель",
                    callback_data="choose_model",
                )
            ],
            [
                InlineKeyboardButton(
                    text="💾 Выбрать формат вывода",
                    callback_data="choose_output_format",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Закрыть",
                    callback_data="close",
                ),
            ],
        ]
    )
    return kb


def db_menu_kb():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            # [
            #     InlineKeyboardButton(
            #         text="[TEST] video_snapshots",
            #         callback_data="video_snapshots",
            #     )
            # ],
            [
                InlineKeyboardButton(
                    text="[TEST] airtravel",
                    callback_data="airtravel",
                )
            ],
            [
                InlineKeyboardButton(
                    text="Ввести свой URL",
                    callback_data="custom",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Отменить",
                    callback_data="cancel",
                )
            ],
        ]
    )
    return kb


def custom_db_menu_kb():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Отменить",
                    callback_data="cancel",
                )
            ],
        ]
    )
    return kb


def model_menu_kb():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="deepseek-v4-pro",
                    callback_data="deepseek-v4-pro",
                )
            ],
            [
                InlineKeyboardButton(
                    text="deepseek-v4-flash",
                    callback_data="deepseek-v4-flash",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Отменить",
                    callback_data="cancel",
                )
            ],
        ]
    )
    return kb


def output_format_menu_kb():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Текст",
                    callback_data="text",
                ),
                InlineKeyboardButton(
                    text="CSV",
                    callback_data="csv",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Отменить",
                    callback_data="cancel",
                )
            ],
        ]
    )
    return kb


def exec_menu_kb():
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            # [
            #     InlineKeyboardButton(
            #         text="Изменить в ручную",
            #         callback_data="edit",
            #     )
            # ],
            [
                InlineKeyboardButton(
                    text="Исполнить",
                    callback_data="exec",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="Не исполнять",
                    callback_data="no-exec",
                ),
            ],
        ]
    )
    return kb
