from telegram.ext import Application, CommandHandler, MessageHandler, filters

from modules.core.handlers import start, main_menu_fallback
from modules.daily_card.handlers import card_of_day
from modules.readings.handlers import reading_conv

def build_application(token: str):
    app = Application.builder().token(token).build()

    app.add_handler(MessageHandler(filters.Regex("^🃏 Карта дня$"), card_of_day))
    app.add_handler(reading_conv)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, main_menu_fallback))
    app.add_handler(CommandHandler("start", start))

    # сюда потом добавим остальные handlers из модулей

    return app