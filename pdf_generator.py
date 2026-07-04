"""
pdf_generator.py — Tarif PDF üretici (Türkçe karakter destekli)
AI Destekli Akıllı Tarif Öneri Sistemi
"""

import io
from fpdf import FPDF

# Zorluk seviyesi renkleri (RGB)
ZORLUK_RENKLER = {
    "Kolay": (34, 197, 94),   # yeşil
    "Orta":  (234, 179, 8),   # sarı
    "Zor":   (239, 68, 68),   # kırmızı
}


class TarifPDF(FPDF):
    """Tarif için özelleştirilmiş FPDF sınıfı."""

    def header(self):
        # Arka plan şeridi
        self.set_fill_color(15, 23, 42)          # koyu lacivert
        self.rect(0, 0, 210, 30, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 18)
        self.set_y(8)
        self.cell(0, 14, "AI Tarif Asistani", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "", 9)
        self.set_text_color(148, 163, 184)
        self.cell(0, 6, "Google Gemini ile uretildi", align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(148, 163, 184)
        self.cell(0, 10, f"Sayfa {self.page_no()}", align="C")


def _safe(text: str) -> str:
    """Türkçe karakterleri Latin-1 uyumlu ASCII'ye dönüştürür (fpdf fallback)."""
    replacements = {
        "ş": "s", "Ş": "S", "ı": "i", "İ": "I",
        "ğ": "g", "Ğ": "G", "ü": "u", "Ü": "U",
        "ö": "o", "Ö": "O", "ç": "c", "Ç": "C",
    }
    for tr, en in replacements.items():
        text = text.replace(tr, en)
    return text


def tarif_pdf_olustur(tarif: dict) -> bytes:
    """
    Tarif sözlüğünden PDF üretir ve bytes olarak döndürür.

    Args:
        tarif: gemini_client.tarif_olustur() tarafından döndürülen dict.

    Returns:
        PDF içeriği bytes formatında.
    """
    pdf = TarifPDF()
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    pdf.set_left_margin(15)
    pdf.set_right_margin(15)

    # ── Yemek Adı ────────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(15, 23, 42)
    pdf.multi_cell(0, 10, _safe(tarif.get("yemek", "Tarif")), align="C")
    pdf.ln(2)

    # ── Açıklama ─────────────────────────────────────────────────────────────
    aciklama = tarif.get("aciklama", "")
    if aciklama:
        pdf.set_font("Helvetica", "I", 11)
        pdf.set_text_color(71, 85, 105)
        pdf.multi_cell(0, 7, _safe(aciklama), align="C")
        pdf.ln(4)

    # ── Bilgi Çubuğu (süre / zorluk / kalori) ────────────────────────────────
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(226, 232, 240)
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(51, 65, 85)

    sure   = tarif.get("sure_dakika", "?")
    zorluk = tarif.get("zorluk", "?")
    kalori = tarif.get("kalori", "?")

    col_w = (210 - 30) / 3
    items = [
        (f"Sure: {sure} dk", ""),
        (f"Zorluk: {_safe(zorluk)}", ""),
        (f"Kalori: {kalori} kcal", ""),
    ]
    pdf.set_x(15)
    for label, _ in items:
        pdf.cell(col_w, 12, label, border=1, align="C", fill=True)
    pdf.ln(16)

    # ── Malzemeler ────────────────────────────────────────────────────────────
    _section_title(pdf, "Malzemeler")
    malzemeler = tarif.get("malzemeler", [])
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(51, 65, 85)
    for m in malzemeler:
        pdf.set_x(20)
        pdf.cell(5, 7, chr(149))   # • bullet
        pdf.multi_cell(0, 7, _safe(str(m)))
    pdf.ln(4)

    # ── Yapılışı ──────────────────────────────────────────────────────────────
    _section_title(pdf, "Yapilisi")
    yapilis = tarif.get("yapilis", [])
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(51, 65, 85)
    for i, adim in enumerate(yapilis, 1):
        # Adım numarasını temizle (model bazen "1. " prefix koyuyor)
        adim_temiz = str(adim).lstrip("0123456789.-) ").strip()
        pdf.set_x(15)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(8, 8, f"{i}.")
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 8, _safe(adim_temiz))
    pdf.ln(4)

    # ── Sunum Önerisi ─────────────────────────────────────────────────────────
    sunum = tarif.get("sunum_onerisi", "")
    if sunum:
        _section_title(pdf, "Sunum Onerisi")
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(51, 65, 85)
        pdf.multi_cell(0, 7, _safe(sunum))
        pdf.ln(4)

    # ── Alternatif Tarifler ───────────────────────────────────────────────────
    alternatifler = tarif.get("alternatif_tarifler", [])
    if alternatifler:
        _section_title(pdf, "Alternatif Tarifler")
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(51, 65, 85)
        for alt in alternatifler:
            pdf.set_x(20)
            pdf.cell(5, 7, chr(149))
            pdf.multi_cell(0, 7, _safe(str(alt)))

    # ── PDF bytes döndür ─────────────────────────────────────────────────────
    buffer = io.BytesIO()
    pdf_bytes = pdf.output()
    if isinstance(pdf_bytes, bytearray):
        return bytes(pdf_bytes)
    return pdf_bytes


def _section_title(pdf: FPDF, baslik: str) -> None:
    """Bölüm başlığı çizer."""
    pdf.set_fill_color(15, 23, 42)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 9, f"  {baslik}", fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_text_color(0, 0, 0)
