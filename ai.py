# ai.py
import os
from dotenv import load_dotenv
from openai import OpenAI
from utils.logger import logger
import httpx 
load_dotenv()

# Явно создаём клиент без прокси
http_client = httpx.Client(
    timeout=30.0,
    # proxies=None,  # если прокси не нужны — можно вообще не указывать
)

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    http_client=http_client,
)

def generate_tarot_reading(reading_type: str = "карта дня", question: str = None, user_name: str = "Странник"):
    prompt = f"""
Ты — таролог. Вытяни одну карту Старших Арканов для "{reading_type}".
Пользователь: {user_name}.
Ответь только в формате:
🃏 **Название карты**

Краткая трактовка и совет (2–3 предложения).

✨ Энергия дня:
"""

    try:
        response = client.chat.completions.create(
            model="openrouter/free",   # ← твоя модель
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.8,
        )
        raw_content = response.choices[0].message.content or ''
        raw_content = raw_content.strip()

        if not raw_content or len(raw_content) < 20:
            logger.warning("Модель вернула пустой или слишком короткий ответ")
            return (
                "🃏 **Солнце**\n\n"
                "Сегодня день света, радости и ясности. Всё складывается в твою пользу. ✨\n"
                "Энергия дня: тепло, успех, позитив."
            )

        return raw_content
    except Exception as e:
        logger.error(f"Исключение OpenRouter: {repr(e)}")
        return "🃏 **Временная карта** (ошибка генерации)"