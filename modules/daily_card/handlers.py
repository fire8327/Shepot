# modules/daily_card/handlers.py
import asyncio
import random
from telegram import Update
from telegram.ext import ContextTypes
from datetime import date
from utils.logger import logger
from utils.keyboards import main_menu_keyboard
from ai import generate_tarot_reading

# Список мистических фраз для анимации (можно дополнить)
MAGIC_PHRASES = [
    "🕯️ Колода шепчет... Тасую карты...",
    "🌙 Арканы собираются... Слушаю их голос...",
    "🔮 Зеркало Судеб открывается... Жди...",
    "🃏 Карты думают о тебе... Уже близко...",
    "✨ Древние символы просыпаются...",
    "🌑 Туман рассеивается... Судьба говорит...",
    "🪬 Энергия течёт... Почти готова...",
    "🔥 Огонь в колоде разгорается...",
    "💫 Вселенная подмигивает... Ещё мгновение...",
    "🌟 Свет карт пробивается сквозь тьму...",
]

async def card_of_day(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    chat_id = update.effective_chat.id
    today = date.today().isoformat()

    logger.info(f"Запрос карты дня от пользователя {user_id}")

    # Проверка: уже получена сегодня?
    last_card_date = context.bot_data.get(f"last_card_date_{user_id}")
    if last_card_date == today:
        await update.message.reply_text(
            "Твоя карта дня на сегодня уже раскрыта 🌙\n\n"
            "Приходи завтра за новой мудростью! ✨",
            reply_markup=main_menu_keyboard()
        )
        return

    # Отправляем первое сообщение
    loading_msg = await context.bot.send_message(
        chat_id=chat_id,
        text=random.choice(MAGIC_PHRASES),
        parse_mode="Markdown"
    )

    # Запускаем анимацию редактирования в фоне
    async def animate_loading():
        i = 0
        while True:
            await asyncio.sleep(random.uniform(2.0, 3.5))  # интервал 2–3.5 сек
            new_text = random.choice(MAGIC_PHRASES)
            try:
                await loading_msg.edit_text(
                    text=new_text,
                    parse_mode="Markdown"
                )
            except Exception as e:
                logger.debug(f"Ошибка анимации: {e}")
                break  # если сообщение удалено или ошибка — выходим

            i += 1
            if i > 10:  # защита от бесконечного цикла
                break

    animation_task = asyncio.create_task(animate_loading())

    # Генерируем карту
    try:
        card_text = generate_tarot_reading(
            reading_type="карта дня",
            user_name=user.first_name or "Странник"
        )
    except Exception as e:
        logger.error(f"Ошибка генерации карты дня: {e}")
        card_text = (
            "🃏 **Звезда**\n\n"
            "Сегодня свет надежды рядом. Доверяй себе — всё складывается в твою пользу. ✨\n\n"
            "(Временная карта — произошла ошибка генерации)"
        )

    # Останавливаем анимацию
    animation_task.cancel()

    # Финальное редактирование
    final_text = (
        f"🌑 *Твоя Карта Дня, {user.first_name or 'Странник'}* ({today})\n\n"
        f"{card_text}\n\n"
        "Запомни эту энергию на день вперёд 🌟"
    )

    try:
        await loading_msg.edit_text(
            text=final_text,
            parse_mode="Markdown"
            # reply_markup=main_menu_keyboard() — убрали, как обсуждали ранее
        )
    except Exception as e:
        # Если редактирование не удалось (редко) — отправляем новое
        logger.warning(f"Ошибка edit_text: {e}")
        await context.bot.send_message(
            chat_id=chat_id,
            text=final_text,
            parse_mode="Markdown",
            reply_markup=main_menu_keyboard()
        )
        await loading_msg.delete()

    # Запоминаем дату
    context.bot_data[f"last_card_date_{user_id}"] = today