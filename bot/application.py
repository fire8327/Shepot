from telegram.ext import Application, CommandHandler, MessageHandler, filters

from modules.core.handlers import start, main_menu_fallback

def build_application(token: str):
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, main_menu_fallback))

    # сюда потом добавим остальные handlers из модулей

    return app