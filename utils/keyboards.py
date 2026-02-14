from telegram import ReplyKeyboardMarkup, KeyboardButton

def main_menu_keyboard():
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton("🃏 Карта дня")],
            [KeyboardButton("🔮 Расклад")],
            [KeyboardButton("👤 Профиль"), KeyboardButton("🤝 Пригласить")],
        ],
        resize_keyboard=True
    )