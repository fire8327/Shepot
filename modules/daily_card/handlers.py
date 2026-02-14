# modules/daily_card/handlers.py
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from datetime import date, datetime
from utils.logger import logger
from utils.keyboards import main_menu_keyboard
from ai import generate_tarot_reading

async def card_of_day(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    today = date.today().isoformat()

    # Временная проверка (пока без БД)
    last_card = context.bot_data.get(f"last_card_{user.id}")
    if last_card == today:
        await update.message.reply_text(
            "Твоя карта дня на сегодня уже раскрыта 🌙\n\n"
            "Приходи завтра за новой мудростью!",
            reply_markup=main_menu_keyboard()
        )
        return

    # Пока заглушка, потом заменим на реальный промпт
    # card = generate_tarot_reading("карта дня", user_name=user.first_name or "Странник")
    card = "🃏 **Колесо Фортуны**\n\nСегодня день перемен и неожиданных поворотов. Доверяй потоку — Вселенная готовит для тебя подарок. ✨"

    await update.message.reply_markdown(
        f"🌑 *Твоя Карта Дня, {user.first_name or 'Странник'}*\n\n{card}\n\n"
        "Запомни её энергию на весь день.",
        reply_markup=main_menu_keyboard()
    )

    # Запоминаем дату (в памяти бота, пока без БД)
    context.bot_data[f"last_card_{user.id}"] = today
    logger.info(f"Карта дня выдана пользователю {user.id} на {today}")