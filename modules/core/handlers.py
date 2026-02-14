from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters

from database.connection import get_connection
from utils.logger import logger
from utils.keyboards import main_menu_keyboard
from bot.config import START_TEXT, MAIN_MENU_TEXT

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id

    # conn = get_connection()
    # with conn.cursor() as cur:
    #     cur.execute("""
    #         INSERT INTO users (user_id, username, first_name, last_active)
    #         VALUES (%s, %s, %s, CURRENT_DATE)
    #         ON CONFLICT (user_id) DO UPDATE
    #         SET last_active = CURRENT_DATE
    #         RETURNING readings_balance
    #     """, (user_id, user.username, user.first_name))
    #     balance = cur.fetchone()['readings_balance']
    #     conn.commit()
    # conn.close()

    # Проверяем реферал
    if context.args:
        ref_param = context.args[0]
        if ref_param.startswith("ref"):
            try:
                referrer_id = int(ref_param[3:])
                if referrer_id != user_id:
                    # Начислить бонус рефереру и новому (позже реализуем)
                    logger.info(f"Реферал: {user_id} от {referrer_id}")
            except:
                pass

    await update.message.reply_html(
        START_TEXT,
        reply_markup=main_menu_keyboard()
    )

    # Если баланс 0 — можно сразу показать teaser
    if balance == 0:
        await update.message.reply_text("Ты новенькая? Получи 3 бесплатных превью-расклада прямо сейчас! ✨")

async def main_menu_fallback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        MAIN_MENU_TEXT,
        reply_markup=main_menu_keyboard()
    )