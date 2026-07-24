from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from aiogram.types import ReplyKeyboardMarkup,ReplyKeyboardRemove, InlineKeyboardButton

del_kb = ReplyKeyboardRemove()

start_kb = InlineKeyboardBuilder()
start_kb.add(
    InlineKeyboardButton(text="Подробнее о сервисе", callback_data="more_info"),
    InlineKeyboardButton(text="📖 Инструкция", callback_data="instruction")
)
start_kb.adjust(1)


edit_kb = InlineKeyboardBuilder()
edit_kb.add(
    InlineKeyboardButton(text="Сохранить", callback_data="save"),
    InlineKeyboardButton(text="Изменить", callback_data="edit"),
    InlineKeyboardButton(text="Отмена", callback_data="cancel")
)
edit_kb.adjust(2, 1)


def create_list_kb(words):
    
    buttons = [InlineKeyboardButton(text=word, callback_data=f"{word}") for word in words]
    list_kb = InlineKeyboardBuilder()
    for button in buttons:
        list_kb.add(button)

    list_kb.adjust(2)
    return list_kb.as_markup()

delete_kb = InlineKeyboardBuilder()
delete_kb.add(
    InlineKeyboardButton(text="Фото", callback_data="photo_w"),
    InlineKeyboardButton(text="Назад", callback_data="back"),
    InlineKeyboardButton(text="Удалить", callback_data="delete")
)
delete_kb.adjust(1)

delete1_kb = InlineKeyboardBuilder()
delete1_kb.add(
    InlineKeyboardButton(text="Назад", callback_data="back")
)













Premium_kb = InlineKeyboardBuilder()
Premium_kb.add(
    InlineKeyboardButton(text="🔹Базовая-100₽🔹", callback_data="base_p"),
    InlineKeyboardButton(text="🔥Продвинутая-250₽🔥", callback_data="pro_p"),
    InlineKeyboardButton(text="👑Премиум-500₽👑", callback_data="premium_p")
)
Premium_kb.adjust(2)