import os
from dotenv import load_dotenv

from database.schema import init_db
from bot.application import build_application
from utils.logger import logger

load_dotenv()

def main():
    # init_db()
    logger.info("База инициализирована")

    token = os.getenv("TOKEN")
    if not token:
        logger.error("TOKEN не найден в .env")
        return

    app = build_application(token)
    logger.info("Бот стартует...")
    app.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == "__main__":
    main()