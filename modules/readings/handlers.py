# modules/readings/handlers.py
import asyncio
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler, MessageHandler, filters, CallbackQueryHandler
from utils.logger import logger
from utils.keyboards import main_menu_keyboard
from ai import generate_preview, generate_full_reading

# Состояния ConversationHandler
SELECT_TYPE, CUSTOM_QUESTION, CONFIRM_FULL = range(3)

READING_TYPES = {
    "любовь": "Любовь и отношения 💖",
    "карьера": "Карьера и деньги 💼",
    "саморазвитие": "Саморазвитие и путь 🌱",
    "свой вопрос": "Свой вопрос ❓",
}

# Список фраз для анимации (для превью и полного расклада)
MAGIC_PHRASES = [
    "🕯️ Колода шепчет... Тасую карты...",
    "🌙 Арканы собираются... Слушаю их голос...",
    "🔮 Зеркало Судеб открывается... Жди...",
    "🃏 Карты думают о тебе... Уже близко...",
    "✨ Древние символы просыпаются...",
    "🌑 Туман рассеивается... Судьба говорит...",
    "🪬 Энергия течёт... Почти готово...",
    "🔥 Огонь в колоде разгорается...",
    "💫 Вселенная подмигивает... Ещё мгновение...",
    "🌟 Свет карт пробивается сквозь тьму...",
]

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
    # Определяем message и user
    if isinstance(update_or_query, Update):
        message = update_or_query.message
        user = update_or_query.effective_user
    else:  # CallbackQuery
        query = update_or_query
        message = query.message
        user = query.from_user

    reading_type = context.user_data.get("reading_type", "общий")
    question = context.user_data.get("question")

    logger.info(f"Генерация превью | Тип: {reading_type} | Вопрос: {question} | Пользователь: {user.first_name or 'Аноним'} ({user.id})")

    # Отправляем сообщение-заглушку
    loading_msg = await message.reply_text(
        random.choice(MAGIC_PHRASES),
        parse_mode="Markdown"
    )

    # Анимация в фоне
    async def animate_loading(loading_msg):
        phrases = MAGIC_PHRASES.copy()
        random.shuffle(phrases)
        i = 0
        while True:
            await asyncio.sleep(2.2 + random.random() * 1.5)
            new_text = phrases[i % len(phrases)]
            try:
                await loading_msg.edit_text(new_text, parse_mode="Markdown")
            except:
                break
            i += 1
            if i > 12:
                break

    animation_task = asyncio.create_task(animate_loading(loading_msg))

    try:
        preview_text = generate_preview(
            reading_type=reading_type,
            question=question,
            user_name=user.first_name or "Странник"
        )

        # Защита от None / пустоты / короткого ответа
        if preview_text is None:
            preview_text = ""
        preview_text = (preview_text or "").strip()

        if not preview_text or len(preview_text) < 50:
            logger.warning(f"Превью слишком короткое или пустое: {repr(preview_text[:100])}")
            preview_text = (
                "🃏 Временное превью (карты молчат)\n\n"
                "Сегодня колода шепчет очень тихо... "
                "Попробуй выбрать другой вопрос или подожди немного — иногда энергия раскрывается позже. ✨\n\n"
                "Полная версия покажет гораздо больше."
            )
        else:
            logger.info(f"Превью успешно, длина: {len(preview_text)} символов")

    except Exception as e:
        logger.error(f"Критическая ошибка при генерации превью: {type(e).__name__} - {str(e)}", exc_info=True)
        preview_text = (
            "🃏 Временное превью\n\n"
            "Что-то пошло не так с колодой... "
            "Попробуй позже или напиши мне, если проблема повторяется."
        )

    # Останавливаем анимацию
    animation_task.cancel()

    # Финальное редактирование сообщения
    await loading_msg.edit_text(
        f"Превью: {reading_type.capitalize()}\n\n{preview_text}",
        parse_mode="Markdown"
    )

    # Кнопки под превью
    keyboard = [
        [InlineKeyboardButton("Полный расклад ✨", callback_data="full_reading")],
        [InlineKeyboardButton("Новый расклад", callback_data="new_reading")],
        [InlineKeyboardButton("В меню", callback_data="cancel")]
    ]

    await loading_msg.reply_text(
        "Выбери действие ниже 👇",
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

    # Анимация для полного расклада
    loading_msg = await query.message.reply_text(
        random.choice(MAGIC_PHRASES),
        parse_mode="Markdown"
    )

    async def animate_loading(loading_msg):
        phrases = MAGIC_PHRASES.copy()
        random.shuffle(phrases)
        i = 0
        while True:
            await asyncio.sleep(2.2 + random.random() * 1.5)
            new_text = phrases[i % len(phrases)]
            try:
                await loading_msg.edit_text(new_text, parse_mode="Markdown")
            except:
                break
            i += 1
            if i > 12:
                break

    animation_task = asyncio.create_task(animate_loading(loading_msg))

    try:
        full_text = generate_full_reading(
            reading_type=context.user_data.get("reading_type", "общий"),
            question=context.user_data.get("question"),
            user_name=query.from_user.first_name or "Странник"
        )
    except Exception as e:
        logger.error(f"Ошибка при генерации полного расклада: {e}")
        full_text = "Полный расклад временно недоступен\nПопробуй позже или купи баланс."

    animation_task.cancel()

    await loading_msg.edit_text(
        f"Полный расклад: {context.user_data.get('reading_type', 'Общий').capitalize()}\n\n{full_text}\n\n✨",
        parse_mode="Markdown"
    )

    await loading_msg.reply_text(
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