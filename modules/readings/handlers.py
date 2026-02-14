# modules/readings/handlers.py
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, MessageHandler, filters, CallbackQueryHandler
from utils.logger import logger
from utils.keyboards import main_menu_keyboard
from ai import generate_tarot_reading

# Состояния ConversationHandler
SELECT_TYPE, CUSTOM_QUESTION, CONFIRM_FULL = range(3)

READING_TYPES = {
    "любовь": "Любовь и отношения 💖",
    "карьера": "Карьера и деньги 💼",
    "саморазвитие": "Саморазвитие и путь 🌱",
    "свой вопрос": "Свой вопрос ❓",
}

async def start_reading(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(text, callback_data=key)]
        for key, text in READING_TYPES.items()
    ]
    keyboard.append([InlineKeyboardButton("Отмена", callback_data="cancel")])

    await update.message.reply_text(
        "Какой расклад тебе нужен сегодня? Выбери путь...",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    return SELECT_TYPE

async def select_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "cancel":
        await query.edit_message_text("Отменено 🌑", reply_markup=None)
        return ConversationHandler.END

    context.user_data["reading_type"] = query.data

    if query.data == "свой вопрос":
        await query.edit_message_text(
            "Расскажи свой вопрос подробно... Я слушаю внимательно 🕯️",
            reply_markup=None
        )
        return CUSTOM_QUESTION
    else:
        return await do_preview(query, context)

async def custom_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["question"] = update.message.text
    return await do_preview(update, context)

async def do_preview(update_or_query, context: ContextTypes.DEFAULT_TYPE):
    """
    Генерирует и отправляет превью-расклад.
    Обрабатывает как обычное сообщение, так и callback_query.
    """
    # Определяем message и user в зависимости от типа update_or_query
    if isinstance(update_or_query, Update):
        message = update_or_query.message
        user = update_or_query.effective_user
    else:  # CallbackQuery
        query = update_or_query
        message = query.message
        user = query.from_user

    reading_type = context.user_data.get("reading_type", "общий")
    question = context.user_data.get("question")

    logger.info(
        f"Генерация превью | Тип: {reading_type} | Вопрос: {question} | "
        f"Пользователь: {user.first_name or 'Аноним'} ({user.id})"
    )

    try:
        preview_text = generate_tarot_reading(
            reading_type=reading_type,
            question=question,
            user_name=user.first_name or "Странник",
            is_full=False
        )

        # Защита от None, пустоты и слишком коротких ответов
        if preview_text is None:
            preview_text = ""
        preview_text = (preview_text or "").strip()

        if not preview_text or len(preview_text) < 80:
            logger.warning(f"Превью пришло пустым или коротким: {repr(preview_text[:100])}")
            preview_text = (
                "🃏 **Временное превью (карты молчат)**\n\n"
                "Сегодня колода шепчет очень тихо... "
                "Попробуй выбрать другой вопрос или подожди немного — иногда энергия раскрывается позже. ✨\n\n"
                "Полная версия покажет гораздо больше."
            )
        else:
            logger.info(f"Превью успешно, длина: {len(preview_text)} символов")

    except Exception as e:
        logger.error(f"Критическая ошибка при генерации превью: {type(e).__name__} - {str(e)}", exc_info=True)
        preview_text = (
            "🃏 **Временное превью**\n\n"
            "Что-то пошло не так с колодой... "
            "Попробуй позже или напиши мне, если проблема повторяется."
        )

    # Кнопки под превью
    keyboard = [
        [InlineKeyboardButton("Полный расклад ✨", callback_data="full_reading")],
        [InlineKeyboardButton("Новый расклад", callback_data="new_reading")],
        [InlineKeyboardButton("В меню", callback_data="cancel")]
    ]

    # Отправляем превью
    await message.reply_markdown(
        f"**Превью: {reading_type.capitalize()}**\n\n{preview_text}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

    return CONFIRM_FULL

async def confirm_full(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "cancel":
        await query.edit_message_text("Возвращаемся в меню 🌑", reply_markup=None)
        context.user_data.clear()
        return ConversationHandler.END

    if query.data == "new_reading":
        await query.edit_message_text("Выбирай новый путь...", reply_markup=None)
        return await start_reading(update, context)

    # Здесь будет проверка баланса в будущем
    # Пока симулируем полный расклад
    try:
        full_text = generate_tarot_reading(
            reading_type=context.user_data.get("reading_type", "общий"),
            question=context.user_data.get("question"),
            user_name=query.from_user.first_name or "Странник",
            is_full=True
        )
    except:
        full_text = "Полный расклад временно недоступен... Попробуй позже или купи баланс."

    await query.edit_message_text(
        f"**Полный расклад: {context.user_data.get('reading_type', 'Общий').capitalize()}**\n\n{full_text}\n\n✨",
        reply_markup=None
    )

    # Предложение поделиться
    await query.message.reply_text(
        "Понравилось? Поделись с подругой или пригласи её в бот! 🌙",
        reply_markup=main_menu_keyboard()
    )

    context.user_data.clear()
    return ConversationHandler.END

# ConversationHandler
reading_conv = ConversationHandler(
    entry_points=[MessageHandler(filters.Regex("^🔮 Расклад$"), start_reading)],
    states={
        SELECT_TYPE: [CallbackQueryHandler(select_type)],
        CUSTOM_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, custom_question)],
        CONFIRM_FULL: [CallbackQueryHandler(confirm_full)],
    },
    fallbacks=[],
    allow_reentry=True
)