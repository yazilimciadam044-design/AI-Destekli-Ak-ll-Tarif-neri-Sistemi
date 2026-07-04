"""
gemini_client.py — Google Gemini API entegrasyonu
AI Destekli Akıllı Tarif Öneri Sistemi
"""

import json
import re
from typing import Optional

from google import genai
from google.genai import types

# ── Prompt Şablonu ──────────────────────────────────────────────────────────

PROMPT_TEMPLATE = """
Sen deneyimli bir aşçısın. Kullanıcının elindeki malzemelere bakarak en uygun tarifi öneriyorsun.

Elimde şu malzemeler var: {malzemeler}

{hedef_tarif_mesaji}

{hariç_tut}

Aşağıdaki JSON şemasında SADECE JSON döndür.
Markdown kod bloğu (```json) KULLANMA. Sadece ham JSON yaz.

{{
  "yemek": "string — yemeğin adı",
  "aciklama": "string — yemeğin kısa ve iştah açıcı tanımı (2-3 cümle)",
  "sure_dakika": number,
  "zorluk": "Kolay | Orta | Zor",
  "malzemeler": ["malzeme1 (miktar)", "malzeme2 (miktar)"],
  "yapilis": [
    "1. Adım açıklaması",
    "2. Adım açıklaması"
  ],
  "kalori": number,
  "sunum_onerisi": "string — nasıl servis edileceği",
  "alternatif_tarifler": ["tarif1", "tarif2", "tarif3"]
}}
"""

HARIÇ_TUT_TEMPLATE = "Lütfen şu tarifleri ÖNERMEdi: {liste}. Farklı bir yemek öner."
HEDEF_TARIF_TEMPLATE = "Kullanıcı ÖZELLİKLE şu tarifi istiyor: '{hedef}'. Lütfen eldeki malzemelerle bu tarifi (veya en yakın halini) oluştur."


# ── Ana Fonksiyon ────────────────────────────────────────────────────────────

def tarif_olustur(
    malzemeler: str,
    api_key: str,
    exclude: Optional[list[str]] = None,
    groq_api_key: str = "",
    hedef_tarif: str = "",
) -> dict:
    """
    Gemini API'ye istek atar. Başarısız olursa yedek olarak Groq API'yi dener.
    """
    if not api_key or not api_key.strip():
        raise ValueError("Gemini API anahtarı boş olamaz.")

    if not malzemeler or not malzemeler.strip():
        raise ValueError("Malzeme listesi boş olamaz.")

    malzeme_str = _normalize_malzemeler(malzemeler)
    hariç_tut_str = ""
    if exclude:
        hariç_tut_str = HARIÇ_TUT_TEMPLATE.format(liste=", ".join(exclude))

    hedef_tarif_mesaji = ""
    if hedef_tarif and hedef_tarif.strip():
        hedef_tarif_mesaji = HEDEF_TARIF_TEMPLATE.format(hedef=hedef_tarif.strip())

    prompt = PROMPT_TEMPLATE.format(
        malzemeler=malzeme_str,
        hariç_tut=hariç_tut_str,
        hedef_tarif_mesaji=hedef_tarif_mesaji,
    )

    client = genai.Client(api_key=api_key.strip())

    try:
        response = client.models.generate_content(
            model='gemini-flash-latest',
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=8192,
            ),
        )
        raw_text = response.text.strip()
    except Exception as gemini_err:
        if groq_api_key and groq_api_key.strip():
            try:
                import groq
                g_client = groq.Groq(api_key=groq_api_key.strip())
                completion = g_client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model="llama-3.3-70b-versatile",
                    temperature=0.7,
                    max_tokens=8192,
                )
                raw_text = completion.choices[0].message.content.strip()
            except Exception as groq_err:
                raise RuntimeError(f"Gemini çöktü ve yedek Groq API de hata verdi: {groq_err}") from groq_err
        else:
            raise RuntimeError(f"Gemini API hatası: {gemini_err}\n(Not: Yedek Groq API anahtarı ayarlanmamış.)") from gemini_err

    return _parse_json_response(raw_text)


# ── Yardımcı Fonksiyonlar ────────────────────────────────────────────────────

def _normalize_malzemeler(malzemeler: str) -> str:
    """Satır veya virgülle ayrılmış malzemeleri temizlenmiş virgüllü formata çevirir."""
    items = re.split(r"[,\n]+", malzemeler)
    return ", ".join(item.strip() for item in items if item.strip())


def _parse_json_response(raw: str) -> dict:
    """
    Model yanıtından JSON'u çıkarır ve ayrıştırır.
    Model bazen markdown blok (```json ... ```) döndürebilir; temizlenir.
    """
    # Markdown kod bloğunu temizle
    clean = re.sub(r"```(?:json)?", "", raw, flags=re.IGNORECASE).strip()
    clean = clean.rstrip("`").strip()

    # İlk { ile son } arasını al
    start = clean.find("{")
    end = clean.rfind("}") + 1
    if start == -1 or end == 0:
        raise ValueError(
            "Model geçerli bir JSON yanıtı döndürmedi.\n"
            f"Ham yanıt: {raw[:300]}"
        )

    json_str = clean[start:end]
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"JSON ayrıştırma hatası: {e}\nHam yanıt: {raw[:300]}"
        ) from e

    # Gerekli alanları kontrol et
    required_fields = [
        "yemek", "aciklama", "sure_dakika", "zorluk",
        "malzemeler", "yapilis", "kalori", "sunum_onerisi", "alternatif_tarifler",
    ]
    missing = [f for f in required_fields if f not in data]
    if missing:
        raise ValueError(f"Modelin JSON'unda eksik alanlar: {missing}")

    return data
