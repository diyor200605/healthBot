from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


kb_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Узнать симптомы🔍")],
        [KeyboardButton(text="История симптомов📝")],
        [KeyboardButton(text="Найти ближайшее мед учреждение🏥")],
    ],
)


def kb_corousel(current_idx, total_count) -> InlineKeyboardMarkup:
    keyboard = []

    keyboard.append(
        [
            InlineKeyboardButton(
                text="📍 Открыть локацию", callback_data=f"open_{current_idx}"
            )
        ]
    )

    navigation = []

    if current_idx > 0:
        navigation.append(
            InlineKeyboardButton(
                text="⬅️Предыдущее", callback_data=f"prev_{current_idx}"
            )
        )

    if current_idx < total_count - 1:
        navigation.append(
            InlineKeyboardButton(text="Следующее➡️", callback_data=f"next_{current_idx}")
        )

    if navigation:
        keyboard.append(navigation)

    keyboard.append(
        [InlineKeyboardButton(text="📋 Вернуться в меню", callback_data="back_to_menu")]
    )

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
