import os
from dotenv import load_dotenv
import groq
import json

load_dotenv()
groq_api_key = os.environ.get("GROQ_API_KEY")

prompt = """
Sen deneyimli bir aşçısın. Kullanıcının elindeki malzemelere bakarak en uygun tarifi öneriyorsun.

Elimde şu malzemeler var: patates, yumurta, marul, soğan, biber

Aşağıdaki JSON şemasında SADECE JSON döndür.
Markdown kod bloğu (```json) KULLANMA. Sadece ham JSON yaz.

{
  "yemek": "string — yemeğin adı",
  "aciklama": "string — yemeğin kısa ve iştah açıcı tanımı (2-3 cümle)",
  "sure_dakika": 30,
  "zorluk": "Kolay | Orta | Zor",
  "malzemeler": ["malzeme1 (miktar)", "malzeme2 (miktar)"],
  "yapilis": [
    "1. Adım açıklaması",
    "2. Adım açıklaması"
  ],
  "kalori": 200,
  "sunum_onerisi": "string — nasıl servis edileceği",
  "alternatif_tarifler": ["tarif1", "tarif2", "tarif3"]
}
"""

try:
    g_client = groq.Groq(api_key=groq_api_key.strip())
    completion = g_client.chat.completions.create(
        messages=[{"role": "user", "content": prompt}],
        model="llama-3.3-70b-versatile",
        temperature=0.7,
        max_tokens=4096,
    )
    raw_text = completion.choices[0].message.content.strip()
    print("GROQ YANITI ALINDI. UZUNLUK:", len(raw_text))
    
    # Simple JSON parse test
    clean = raw_text.replace("```json", "").replace("```", "").strip()
    start = clean.find("{")
    end = clean.rfind("}") + 1
    json_str = clean[start:end]
    data = json.loads(json_str)
    print("BASARILI PARSE:", data["yemek"])
except Exception as e:
    print("HATA:", e)
