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
"""
    try:
        response = client.chat.completions.create(
            model=ai_model,  # или твоя стабильная
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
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
Ты — опытный таролог. Сделай **подробное и интересное превью-расклад** на тему "{reading_type}".
Пользователь: {user_name}.
Вопрос: {question or 'Общий расклад'}.

**Обязательно** вытяни **ровно две** карты Старших Арканов.
Для каждой карты обязательно напиши:
- Название карты (жирным)
- Развёрнутая трактовка: минимум 5–8 предложений, эмоционально, позитивно, с примерами из жизни и как это может проявиться у пользователя
- Связи с текущей ситуацией и чувствами

В конце обязательно добавь:
- Короткий, но вдохновляющий намёк на то, что раскроет полный расклад (минимум 3–5 предложений)
- Призыв к действию: "Нажми 'Полный расклад', чтобы узнать всю историю и получить глубокий совет ✨"

**Обязательные требования:**
- Объём текста: минимум 250–400 слов (пиши подробно!)
- Стиль: загадочный, тёплый, вдохновляющий, поддерживающий. Без негатива и страшилок.
- Формат строго соблюдай, не добавляй лишнего текста вне формата.

Начинай сразу с первой карты.
"""
    try:
        response = client.chat.completions.create(
            model=ai_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=900,           # сильно увеличил — хватит на объём
            temperature=0.9,          # чуть выше, чтобы было креативнее
            top_p=0.95,
            presence_penalty=0.2,     # чтобы модель не повторялась
            frequency_penalty=0.3,
        )
        content = response.choices[0].message.content.strip()

        logger.info(f"RAW превью от модели (длина: {len(content)}): {repr(content[:200])}...")

        # Проверка на пустоту/короткость
        if not content or len(content) < 150:
            logger.warning("Превью слишком короткое")
            content = (
                "🃏 **Колесо Фортуны** и **Императрица** (временное превью)\n\n"
                "Судьба делает поворот, а твоя внутренняя сила расцветает. "
                "Это только начало большой истории... Нажми 'Полный расклад' ✨"
            )

        return content

    except Exception as e:
        logger.error(f"Ошибка превью: {e}")
        return (
            "🃏 Временное превью\n\n"
            "Карты шепчут о переменах и твоей силе... "
            "Полная версия раскроет всё глубже. Попробуй позже."
        )

# ──────────────────────────────────────────────
# 3. Полный расклад (3 карты + итог + аффирмация + ритуал)
# ──────────────────────────────────────────────
def generate_full_reading(reading_type: str, question: str = None, user_name: str = "Странник") -> str:
    prompt = f"""
Ты — опытный таролог. Сделай полный, глубокий расклад на тему "{reading_type}".
Пользователь: {user_name}.
Вопрос: {question or 'Общий расклад'}.

Вытяни три карты Старших Арканов (Прошлое — Настоящее — Будущее).
Для каждой карты:
- Название
- 4–7 предложений трактовки (эмоционально, подробно, позитивно)
- Связь с жизнью пользователя

В конце:
- Общий итог и главный совет карт
- Аффирмация на неделю
- Простой ритуал или действие

Стиль: вдохновляющий, поддерживающий, магический, без негатива.
"""
    try:
        response = client.chat.completions.create(
            model=ai_model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,   # больше токенов для детализации
            temperature=0.85,
        )
        content = response.choices[0].message.content.strip()
        return content if len(content) > 100 else "🃏 Полный расклад временный\nКарты говорят о переменах... Попробуй позже."
    except Exception as e:
        logger.error(f"Ошибка полного расклада: {e}")
        return "🃏 Временный полный расклад\nЧто-то пошло не так... Попробуй позже."


# Универсальная функция-заглушка (если нужно)
def generate_tarot_reading(reading_type: str = "карта дня", question: str = None, user_name: str = "Странник", is_full: bool = False):
    if reading_type.lower() == "карта дня":
        return generate_daily_card(user_name)
    elif is_full:
        return generate_full_reading(reading_type, question, user_name)
    else:
        return generate_preview(reading_type, question, user_name)