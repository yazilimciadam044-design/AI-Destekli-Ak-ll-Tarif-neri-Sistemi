"""
app.py — Ana Streamlit Uygulaması
AI Destekli Akıllı Tarif Öneri Sistemi
Geliştirici: Berat Pala
"""

import os
import streamlit as st
from dotenv import load_dotenv

from database import init_db, tarif_kaydet, favori_guncelle, gecmisi_getir, favorileri_getir, tarif_sil
from gemini_client import tarif_olustur
from pdf_generator import tarif_pdf_olustur

# ── Başlangıç ─────────────────────────────────────────────────────────────────
load_dotenv()
init_db()

# ── Sayfa Ayarları ────────────────────────────────────────────
st.set_page_config(page_title="AI Tarif Asistanı", page_icon="👨‍🍳", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

:root {
    --bg-main:       #050505;       /* Zifiri karanlığa yakın arka plan */
    --bg-card:       #111111;       /* Kart arka planı */
    --accent-1:      #FF4500;       /* Neon Turuncu (Ana) */
    --accent-2:      #00E5FF;       /* Elektrik Mavi (Zıt renk) */
    --text-main:     #F3F4F6;
    --text-muted:    #9CA3AF;
    --border-color:  #27272A;
    --radius:        20px;
}

html, body, [class*="css"], .stMarkdown, .stText, p, span, div, li, a, h1, h2, h3 {
    font-family: 'Inter', sans-serif !important;
    color: var(--text-main) !important;
}

/* Arkaplanı her yerde zorla */
.stApp {
    background-color: var(--bg-main) !important;
    background-image: radial-gradient(circle at 15% 50%, rgba(255, 69, 0, 0.05), transparent 25%),
                      radial-gradient(circle at 85% 30%, rgba(0, 229, 255, 0.05), transparent 25%) !important;
}

/* Sidebar Zıt ve Premium Görünüm */
[data-testid="stSidebar"] {
    background-color: #0A0A0A !important;
    border-right: 1px solid var(--border-color);
}
[data-testid="stSidebar"] *, [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] p { 
    color: var(--text-main) !important; 
}
[data-testid="stSidebar"] b { color: var(--accent-1) !important; }

/* İnput Kutuları - Yüksek Kontrast */
.stTextInput input, .stTextArea textarea, div[data-baseweb="input"] > div, div[data-baseweb="textarea"] > div {
    background-color: #1A1A1A !important;
    color: #FFFFFF !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    font-size: 1rem !important;
    transition: all 0.3s ease !important;
}
.stTextInput input:focus, .stTextArea textarea:focus, div[data-baseweb="input"] > div:focus-within, div[data-baseweb="textarea"] > div:focus-within {
    border-color: var(--accent-2) !important;
    box-shadow: 0 0 15px rgba(0, 229, 255, 0.2) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder { color: #52525B !important; }

/* Ana Buton (Gradient & Neon) */
.stButton > button[kind="primary"], .stButton > button {
    background: linear-gradient(135deg, var(--accent-1), #FF8C00) !important;
    color: #000000 !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 800 !important;
    font-size: 1.05rem !important;
    padding: 0.7rem 1.8rem !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 15px rgba(255, 69, 0, 0.3) !important;
}
.stButton > button:hover {
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: 0 8px 25px rgba(255, 69, 0, 0.5) !important;
}

/* Farklı Buton için Zıt Renk Uygulaması */
.stButton > button:not([kind="primary"]) {
    background: transparent !important;
    color: var(--accent-2) !important;
    border: 2px solid var(--accent-2) !important;
    box-shadow: none !important;
}
.stButton > button:not([kind="primary"]):hover {
    background: rgba(0, 229, 255, 0.1) !important;
    box-shadow: 0 4px 15px rgba(0, 229, 255, 0.3) !important;
}

/* Tarif Kartı (Glassmorphism + Neon Border) */
.recipe-card {
    background: rgba(17, 17, 17, 0.6);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(255, 69, 0, 0.3);
    border-radius: var(--radius);
    padding: 2.5rem;
    margin-top: 2rem;
    box-shadow: 0 10px 40px rgba(0,0,0,0.5);
    animation: slideUpFade 0.6s cubic-bezier(0.16, 1, 0.3, 1);
}
@keyframes slideUpFade {
    from { opacity: 0; transform: translateY(40px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* Tarif Başlığı */
.recipe-card h2 {
    font-size: 2.5rem !important;
    font-weight: 900 !important;
    background: linear-gradient(to right, #FFF, var(--accent-2));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem;
}

/* Badge (zorluk, süre) */
.badge-row { display: flex; gap: 10px; flex-wrap: wrap; margin: 1.5rem 0; }
.badge {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 8px 16px; border-radius: 99px;
    font-size: 0.85rem; font-weight: 700; text-transform: uppercase; letter-spacing: 1px;
}
.badge-time   { background: rgba(0, 229, 255, 0.1); color: var(--accent-2); border: 1px solid var(--accent-2); }
.badge-easy   { background: rgba(34, 197, 94, 0.1); color: #4ADE80; border: 1px solid #4ADE80; }
.badge-medium { background: rgba(234, 179, 8, 0.1); color: #FBBF24; border: 1px solid #FBBF24; }
.badge-hard   { background: rgba(239, 68, 68, 0.1); color: #F87171; border: 1px solid #F87171; }
.badge-cal    { background: rgba(255, 69, 0, 0.1); color: var(--accent-1); border: 1px solid var(--accent-1); }

/* Bölüm Başlıkları */
.section-title {
    font-size: 1.1rem; font-weight: 800; color: var(--accent-1);
    text-transform: uppercase; letter-spacing: 0.1em;
    margin: 2rem 0 1rem; padding-bottom: 8px;
    border-bottom: 2px dashed rgba(255, 69, 0, 0.3);
}

/* Yapılış adımları */
.step-item { display: flex; gap: 16px; margin-bottom: 16px; align-items: flex-start; }
.step-num {
    background: var(--accent-2); color: #000;
    width: 32px; height: 32px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.9rem; font-weight: 900; flex-shrink: 0;
    box-shadow: 0 0 10px rgba(0, 229, 255, 0.4);
}
.step-text { color: #E5E7EB; line-height: 1.7; font-size: 1.05rem; }

/* Alternatif tarif etiketleri */
.alt-tag {
    display: inline-block; background: #1A1A1A; border: 1px solid var(--border-color);
    color: #D1D5DB; border-radius: 8px; padding: 6px 14px; margin: 4px;
    font-size: 0.9rem; font-weight: 600; transition: all 0.3s;
}
.alt-tag:hover { border-color: var(--accent-2); color: var(--accent-2); transform: translateY(-2px); }

/* Geçmiş / Favori kartları */
.hist-card {
    background: #111111; border: 1px solid var(--border-color); border-radius: 16px;
    padding: 1.5rem; margin-bottom: 1.2rem; transition: all 0.3s;
}
.hist-card:hover { border-color: var(--accent-1); box-shadow: 0 5px 20px rgba(255, 69, 0, 0.15); transform: translateY(-2px); }

/* Sekme stilleri */
[data-testid="stTabs"] button {
    font-weight: 700 !important; font-size: 1rem !important; letter-spacing: 0.02em;
}
[data-testid="stTabs"] button[aria-selected="true"] { color: var(--accent-1) !important; border-bottom-color: var(--accent-1) !important; }

/* Başlık hero alanı */
.hero { text-align: center; padding: 3rem 0 2rem; }
.hero h1 {
    font-size: 3.5rem; font-weight: 900; letter-spacing: -0.02em;
    background: linear-gradient(135deg, var(--accent-1), var(--accent-2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 0.5rem; filter: drop-shadow(0 2px 10px rgba(255, 69, 0, 0.3));
}
.hero p { color: var(--text-muted); font-size: 1.15rem; font-weight: 500; }

/* Input label */
label { color: var(--text-muted) !important; font-size: 0.9rem !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing: 0.05em; }

hr { border-color: var(--border-color) !important; margin: 2rem 0 !important; }
</style>
""", unsafe_allow_html=True)


# ── Yardımcı Fonksiyonlar ─────────────────────────────────────────────────────

def zorluk_badge(zorluk: str) -> str:
    cls_map = {"Kolay": "badge-easy", "Orta": "badge-medium", "Zor": "badge-hard"}
    icon_map = {"Kolay": "🟢", "Orta": "🟡", "Zor": "🔴"}
    cls  = cls_map.get(zorluk, "badge-easy")
    icon = icon_map.get(zorluk, "⚪")
    return f'<span class="badge {cls}">{icon} {zorluk}</span>'


def render_recipe_card(tarif: dict, card_id: str = "main") -> None:
    """Tarif sözlüğünü güzel bir kart olarak render eder."""
    yemek     = tarif.get("yemek", "Tarif")
    aciklama  = tarif.get("aciklama", "")
    sure      = tarif.get("sure_dakika", "?")
    zorluk    = tarif.get("zorluk", "?")
    malzemeler = tarif.get("malzemeler", [])
    yapilis   = tarif.get("yapilis", [])
    kalori    = tarif.get("kalori", "?")
    sunum     = tarif.get("sunum_onerisi", "")
    alternatifler = tarif.get("alternatif_tarifler", [])

    st.markdown(f"""
    <div class="recipe-card">
        <h2 style="font-size:2rem;font-weight:800;color:#f1f5f9;margin-bottom:0.3rem;">
            🍽️ {yemek}
        </h2>
        <p style="color:#94a3b8;font-size:1rem;margin-bottom:0.5rem;">{aciklama}</p>
        <div class="badge-row">
            <span class="badge badge-time">⏱ {sure} dakika</span>
            {zorluk_badge(zorluk)}
            <span class="badge badge-cal">🔥 {kalori} kcal</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.3], gap="large")

    with col1:
        st.markdown('<div class="section-title">🧂 Malzemeler</div>', unsafe_allow_html=True)
        for m in malzemeler:
            st.markdown(f"- {m}")

        if sunum:
            st.markdown('<div class="section-title">🍴 Sunum Önerisi</div>', unsafe_allow_html=True)
            st.info(sunum)

    with col2:
        st.markdown('<div class="section-title">👨‍🍳 Yapılışı</div>', unsafe_allow_html=True)
        steps_html = ""
        for i, adim in enumerate(yapilis, 1):
            adim_temiz = str(adim).lstrip("0123456789.-) ").strip()
            steps_html += f"""
            <div class="step-item">
                <div class="step-num">{i}</div>
                <div class="step-text">{adim_temiz}</div>
            </div>"""
        st.markdown(steps_html, unsafe_allow_html=True)

    clicked_alt = None
    if alternatifler:
        st.markdown('<div class="section-title">💡 Alternatif Tarifler</div>', unsafe_allow_html=True)
        # Using Streamlit columns to put buttons side-by-side like tags
        cols = st.columns(len(alternatifler) + 1) # extra column for spacing
        for idx, alt in enumerate(alternatifler):
            with cols[idx]:
                if st.button(f"🍴 {alt}", key=f"alt_{card_id}_{idx}", help=f"{alt} tarifini oluştur"):
                    clicked_alt = alt
    return clicked_alt


def render_hist_card(row: dict, show_fav_btn: bool = True) -> None:
    """Geçmiş veya favori kaydını küçük kart olarak gösterir."""
    tarif    = row.get("tarif", {})
    yemek    = tarif.get("yemek", "—")
    sure     = tarif.get("sure_dakika", "?")
    zorluk   = tarif.get("zorluk", "?")
    kalori   = tarif.get("kalori", "?")
    tarih    = row.get("tarih", "")
    row_id   = row.get("id", 0)
    is_fav   = bool(row.get("favori", 0))

    with st.container():
        st.markdown(f"""
        <div class="hist-card">
            <div style="display:flex;justify-content:space-between;align-items:center;">
                <span style="font-weight:700;font-size:1.05rem;">🍽️ {yemek}</span>
                <span style="color:#64748b;font-size:0.82rem;">{tarih}</span>
            </div>
            <div class="badge-row" style="margin-top:8px;">
                <span class="badge badge-time">⏱ {sure} dk</span>
                {zorluk_badge(zorluk)}
                <span class="badge badge-cal">🔥 {kalori} kcal</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_a, col_b, col_c = st.columns([1, 1, 1])
        with col_a:
            # PDF indirme
            try:
                pdf_bytes = tarif_pdf_olustur(tarif)
                st.download_button(
                    label="📥 PDF İndir",
                    data=pdf_bytes,
                    file_name=f"{yemek.replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    key=f"pdf_{row_id}",
                    use_container_width=True,
                )
            except Exception:
                pass

        with col_b:
            if show_fav_btn:
                fav_label = "💛 Favoriden Çıkar" if is_fav else "🤍 Favoriye Ekle"
                if st.button(fav_label, key=f"fav_{row_id}", use_container_width=True):
                    favori_guncelle(row_id, 0 if is_fav else 1)
                    st.rerun()

        with col_c:
            if st.button("🗑️ Sil", key=f"del_{row_id}", use_container_width=True):
                tarif_sil(row_id)
                st.rerun()

        st.markdown("---")


# ── Sidebar ────────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 👨‍🍳 AI Tarif Asistanı")
    st.markdown("---")

    kullanici = st.text_input(
        "👤 Kullanıcı Adı",
        value=st.session_state.get("kullanici", ""),
        placeholder="Adınızı girin...",
        key="kullanici_input",
    )
    if kullanici:
        st.session_state["kullanici"] = kullanici

    st.markdown("---")

    # API anahtarını sadece .env'den al (UI'da gösterme)
    env_key = os.getenv("GEMINI_API_KEY", "")
    st.session_state["api_key"] = env_key

    st.markdown("---")
    st.markdown("""
    <div style="color:#64748b;font-size:0.82rem;line-height:1.6;">
        <b style="color:#94a3b8;">Nasıl Kullanılır?</b><br>
        1. Kullanıcı adını gir<br>
        2. Elindeki malzemeleri yaz<br>
        3. "Tarif Oluştur" butonuna bas 🚀
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("""
    <div style="color:#475569;font-size:0.78rem;text-align:center;">
        Geliştirici: <b>Berat Pala</b><br>
        Powered by Google Gemini ✨
    </div>
    """, unsafe_allow_html=True)


# ── Hero Başlık ─────────────────────────────────────────────────────────────────

st.markdown("""
<div class="hero">
    <h1>👨‍🍳 AI Tarif Asistanı</h1>
    <p>Elindeki malzemeleri gir, yapay zekâ senin için özel tarif oluştursun!</p>
</div>
""", unsafe_allow_html=True)

# ── Sekmeler ──────────────────────────────────────────────────────────────────

tab1, tab2, tab3 = st.tabs(["🍳 Tarif Oluştur", "❤️ Favoriler", "📋 Tarih Geçmişi"])


# ══════════════════════════════════════════════════════════════════════════════
# SEKME 1 — Tarif Oluştur
# ══════════════════════════════════════════════════════════════════════════════

with tab1:
    st.markdown("### 🧂 Malzemelerinizi Girin")
    st.markdown(
        '<p style="color:#94a3b8;font-size:0.9rem;margin-top:-10px;">'
        'Virgülle veya satır satır yazabilirsiniz (örn: domates, peynir, makarna)</p>',
        unsafe_allow_html=True,
    )

    malzeme_input = st.text_area(
        label="Malzemeler",
        placeholder="domates\npeynir\nmakarna\nzeytinyağı\nfesleğen",
        height=160,
        key="malzeme_input",
        label_visibility="collapsed",
    )

    col_btn1, col_btn2, col_spacer = st.columns([1.2, 1.2, 3])
    with col_btn1:
        olustur_btn = st.button("🚀 Tarif Oluştur", type="primary", use_container_width=True)
    with col_btn2:
        farkli_btn = st.button("🔀 Farklı Tarif", use_container_width=True)

    # ── Buton Mantığı ─────────────────────────────────────────────────────────

    api_key  = st.session_state.get("api_key", "")
    kullanici = st.session_state.get("kullanici", "Misafir")

    def api_call(exclude_list=None, hedef=""):
        """API çağrısını yap ve session'a kaydet."""
        if not malzeme_input.strip():
            st.warning("⚠️ Lütfen en az bir malzeme girin.")
            return
        if not api_key.strip():
            st.error("🔑 Lütfen sidebar'dan Gemini API anahtarınızı girin.")
            return
        if not kullanici or not kullanici.strip():
            st.warning("👤 Lütfen sidebar'dan kullanıcı adınızı girin.")
            return

        with st.spinner("🤖 Yapay zekâ tarif hazırlıyor..."):
            try:
                tarif = tarif_olustur(
                    malzemeler=malzeme_input,
                    api_key=api_key,
                    exclude=exclude_list or [],
                    groq_api_key=os.getenv("GROQ_API_KEY", ""),
                    hedef_tarif=hedef,
                )
                row_id = tarif_kaydet(kullanici, malzeme_input, tarif)
                st.session_state["son_tarif"]   = tarif
                st.session_state["son_row_id"]  = row_id
                st.session_state["son_malzeme"] = malzeme_input
                st.session_state["onceki_tarifler"] = (
                    st.session_state.get("onceki_tarifler", []) + [tarif.get("yemek", "")]
                )
            except ValueError as e:
                st.error(f"❌ {e}")
            except RuntimeError as e:
                st.error(f"🌐 {e}")

    if olustur_btn:
        # Yeni arama = geçmiş tarifleri sıfırla
        st.session_state["onceki_tarifler"] = []
        api_call(exclude_list=[])

    if farkli_btn:
        if "son_malzeme" not in st.session_state:
            st.warning("⚠️ Önce bir tarif oluşturun.")
        else:
            # Aynı malzemelerle ama önceki yemekleri hariç tutarak
            api_call(exclude_list=st.session_state.get("onceki_tarifler", []))

    # ── Tarif Kartı Gösterimi ─────────────────────────────────────────────────

    if "son_tarif" in st.session_state:
        tarif    = st.session_state["son_tarif"]
        row_id   = st.session_state.get("son_row_id", 0)

        clicked_alt = render_recipe_card(tarif)
        if clicked_alt:
            # Kullanıcı alternatif bir tarife tıkladıysa hemen onu oluştur.
            api_call(exclude_list=[], hedef=clicked_alt)
            st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        col_fav, col_pdf, col_empty = st.columns([1, 1, 3])

        with col_fav:
            # Favori durumu — veritabanından kontrol et
            gecmis = gecmisi_getir(kullanici)
            row_data = next((r for r in gecmis if r["id"] == row_id), None)
            is_fav = row_data.get("favori", 0) if row_data else 0
            fav_label = "💛 Favoriden Çıkar" if is_fav else "🤍 Favoriye Ekle"
            if st.button(fav_label, key="main_fav", use_container_width=True):
                favori_guncelle(row_id, 0 if is_fav else 1)
                st.rerun()

        with col_pdf:
            try:
                pdf_bytes = tarif_pdf_olustur(tarif)
                st.download_button(
                    label="📥 PDF İndir",
                    data=pdf_bytes,
                    file_name=f"{tarif.get('yemek', 'tarif').replace(' ', '_')}.pdf",
                    mime="application/pdf",
                    key="main_pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"PDF hatası: {e}")


# ══════════════════════════════════════════════════════════════════════════════
# SEKME 2 — Favoriler
# ══════════════════════════════════════════════════════════════════════════════

with tab2:
    kullanici = st.session_state.get("kullanici", "Misafir")
    st.markdown(f"### ❤️ Favori Tariflerim — *{kullanici}*")

    favoriler = favorileri_getir(kullanici)
    if not favoriler:
        st.markdown("""
        <div style="text-align:center;padding:3rem;color:#475569;">
            <div style="font-size:3rem;">💔</div>
            <div style="font-size:1.1rem;margin-top:1rem;">Henüz favori tarifiniz yok.</div>
            <div style="font-size:0.9rem;color:#334155;">Tarif oluşturduktan sonra 🤍 butonuna basın.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"*{len(favoriler)} favori tarif bulundu.*")
        for row in favoriler:
            render_hist_card(row, show_fav_btn=True)


# ══════════════════════════════════════════════════════════════════════════════
# SEKME 3 — Tarih Geçmişi
# ══════════════════════════════════════════════════════════════════════════════

with tab3:
    kullanici = st.session_state.get("kullanici", "Misafir")
    st.markdown(f"### 📋 Tarif Geçmişim — *{kullanici}*")

    gecmis_list = gecmisi_getir(kullanici)
    if not gecmis_list:
        st.markdown("""
        <div style="text-align:center;padding:3rem;color:#475569;">
            <div style="font-size:3rem;">📭</div>
            <div style="font-size:1.1rem;margin-top:1rem;">Henüz tarif oluşturmadınız.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"*Toplam {len(gecmis_list)} tarif oluşturuldu.*")

        # Filtre
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            arama = st.text_input(
                "🔍 Tarif Ara",
                placeholder="Yemek adı veya malzeme...",
                label_visibility="collapsed",
            )
        with col_f2:
            sadece_fav = st.checkbox("❤️ Sadece Favoriler")

        # Filtrele
        filtered = gecmis_list
        if arama.strip():
            arama_lower = arama.strip().lower()
            filtered = [
                r for r in filtered
                if arama_lower in r.get("tarif", {}).get("yemek", "").lower()
                or arama_lower in r.get("malzemeler", "").lower()
            ]
        if sadece_fav:
            filtered = [r for r in filtered if r.get("favori", 0)]

        if not filtered:
            st.info("Arama sonucu bulunamadı.")
        else:
            for row in filtered:
                render_hist_card(row, show_fav_btn=True)
