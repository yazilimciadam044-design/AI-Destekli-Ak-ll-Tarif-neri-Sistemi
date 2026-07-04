import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

try:
    response = client.models.generate_content(
        model='gemini-flash-latest',
        contents="Merhaba, bana domates ve peynirle bir tarif öner. Sadece JSON dön.",
        config=types.GenerateContentConfig(
            temperature=0.7,
            max_output_tokens=2048,
        ),
    )
    print("BASARILI YANIT:")
    print(response.text)
except Exception as e:
    print(f"HATA: {e}")
