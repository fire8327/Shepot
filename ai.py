# ai.py
import os
from dotenv import load_dotenv
from openai import OpenAI
import httpx  # добавь в requirements.txt: httpx==0.27.0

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
Ты — древний таролог. Сделай короткий, поэтичный расклад на тему "{reading_type}".
Пользователь: {user_name}.
Вытяни одну карту (Старший Аркан) и дай краткую трактовку в позитивном ключе.
Формат:
🃏 **Название карты**
Короткое описание и совет (2–4 предложения).
✨ Энергия дня:
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b:free",   # ← твоя модель
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.8,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print(f"Ошибка OpenRouter: {e}")
        return "🃏 **Звезда**\n\nСегодня свет надежды рядом. Доверяй себе — всё складывается в твою пользу. ✨"