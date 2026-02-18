# ai.py
from openai import OpenAI
import os
from dotenv import load_dotenv
from utils.logger import logger

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

ai_model = "openrouter/free"

# ──────────────────────────────────────────────
# 1. Карта дня (короткий, вдохновляющий, 1 карта)
# ──────────────────────────────────────────────
def generate_daily_card(user_name: str = "Странник") -> str:
    prompt = f"""
Ты — мудрый и добрый таролог. Сделай короткий, поэтичный расклад "Карта дня" для {user_name}.
Вытяни одну карту Старших Арканов.
Дай название карты + 3–5 предложений трактовки в позитивном ключе.
В конце — одна аффирмация или совет на день.
Стиль: загадочный, вдохновляющий, поддерживающий, без негатива.
Формат:
🃏 **Название карты**
Трактовка (3–5 предложений).
✨ Аффирмация/совет дня:

Отвечай на русском языке.
"""
    try:
        response = client.chat.completions.create(
            model=ai_model,  # или твоя стабильная
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400,
            temperature=0.85,
        )
        content = response.choices[0].message.content.strip()
        return content if content else "🃏 **Звезда** (временная)\nСегодня свет надежды рядом. ✨"
    except Exception as e:
        logger.error(f"Ошибка генерации карты дня: {e}")
        return "🃏 **Временная карта**\nЧто-то пошло не так... Попробуй позже 🌙"


# ──────────────────────────────────────────────
# 2. Превью расклада (2 карты, намёк на большее)
# ──────────────────────────────────────────────
def generate_preview(reading_type: str, question: str = None, user_name: str = "Странник") -> str:
    prompt = f"""
Ты — опытный таролог. Сделай **превью-расклад** (ровно 1 карта) на тему "{reading_type}".
Пользователь: {user_name}.
Вопрос: {question or 'Общий расклад'}.

Вытяни **ровно одну** карту Старших Арканов.
Для карты:
- **Название карты**
- Трактовка: 1–2 предложения, эмоционально, позитивно, с примерами из жизни
- Короткий намёк: "Это только начало... Полный расклад раскроет гораздо больше"

В конце обязательно:
- Призыв: "Нажми 'Полный расклад ✨', чтобы увидеть всю историю и получить глубокий совет!"

Стиль: тёплый, вдохновляющий, магический. Без негатива.
Объём: 50–150 слов.
Начинай сразу с карты.
Отвечай на русском языке.
"""

    try:
        response = client.chat.completions.create(
            model=ai_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=450,
            temperature=0.85,
        )
        content = response.choices[0].message.content.strip()
        if not content or len(content) < 50:
            return (
                "**🃏 Колесо Фортуны** (временное превью)\n\n"
                "Судьба делает поворот в твою пользу. Сейчас время перемен и новых возможностей.\n"
                "Это только начало большой истории... Нажми 'Полный расклад', чтобы узнать, как это проявится ✨"
            )
        return content
    except Exception as e:
        logger.error(f"Ошибка превью: {e}")
        return "**🃏 Временное превью**\nКарты шепчут о переменах... Нажми 'Полный расклад' ✨"
# ──────────────────────────────────────────────
# 3. Полный расклад (3 карты + итог + аффирмация + ритуал)
# ──────────────────────────────────────────────
def generate_full_reading(reading_type: str, question: str = None, user_name: str = "Странник") -> str:
    prompt = f"""
Ты — мудрый таролог. Это **продолжение** предыдущего расклада на тему "{reading_type}".
Пользователь: {user_name}.
Вопрос: {question or 'Общий расклад'}.

Ранее была вытянута одна карта в превью. Теперь сделай **полный расклад** — **ТРИ** карты Старших Арканов: Прошлое → Настоящее → Будущее.
Учти контекст предыдущей карты и развивай историю дальше.

Для каждой карты:
- **Название карты**
- 3–4 предложений трактовки (подробно, позитивно, эмоционально)
- Связь с жизнью пользователя

В конце:
- Общий итог и главный совет карт
- Аффирмация на неделю
- Простой ритуал или действие на день/неделю

Стиль: вдохновляющий, поддерживающий, магический. Без негатива.
Объём: 150–300 слов.
Отвечай на русском языке.
"""
    try:
        response = client.chat.completions.create(
            model=ai_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.85,
        )
        content = response.choices[0].message.content.strip()
        return content if len(content) > 200 else "**🃏 Полный расклад временный**\nКарты говорят о хорошем... Попробуй позже."
    except Exception as e:
        logger.error(f"Ошибка полного: {e}")
        return "**🃏 Полный расклад временно недоступен**\nПопробуй позже или пополни баланс."


# Универсальная функция-заглушка (если нужно)
def generate_tarot_reading(reading_type: str = "карта дня", question: str = None, user_name: str = "Странник", is_full: bool = False):
    if reading_type.lower() == "карта дня":
        return generate_daily_card(user_name)
    elif is_full:
        return generate_full_reading(reading_type, question, user_name)
    else:
        return generate_preview(reading_type, question, user_name)