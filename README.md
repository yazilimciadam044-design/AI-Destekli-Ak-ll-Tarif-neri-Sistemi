# 👨‍🍳 AI Destekli Akıllı Tarif Öneri Sistemi

**Geliştirici:** Berat Pala  
**Teknolojiler:** Python · Google Gemini API · Streamlit · SQLite

---

## 🚀 Kurulum

### 1. Gereksinimler
Python 3.10+ yüklü olmalıdır.

### 2. Bağımlılıkları Yükle
```bash
pip install -r requirements.txt
```

### 3. API Anahtarı Ayarla (İsteğe Bağlı)
`.env.example` dosyasını kopyalayarak `.env` oluşturun:
```bash
copy .env.example .env
```
Dosyayı açıp `GEMINI_API_KEY=` kısmına anahtarınızı yapıştırın.  
> Alternatif: Anahtarı uygulama sidebar'ından da girebilirsiniz.

### 4. Uygulamayı Başlat
```bash
streamlit run app.py
```

Tarayıcı otomatik açılacaktır: `http://localhost:8501`

---

## 📁 Proje Yapısı

```
├── app.py              # Ana Streamlit uygulaması
├── database.py         # SQLite veritabanı yönetimi
├── gemini_client.py    # Google Gemini API entegrasyonu
├── pdf_generator.py    # PDF üretici (fpdf2)
├── requirements.txt    # Python bağımlılıkları
├── .env.example        # API anahtarı şablonu
├── tarifler.db         # SQLite veritabanı (otomatik oluşur)
└── README.md
```

---

## ✨ Özellikler

| Özellik | Açıklama |
|---|---|
| 🤖 AI Tarif Üretimi | Gemini 1.5 Flash ile anlık tarif |
| 🔀 Farklı Tarif | Aynı malzemelerle yeni öneri |
| ❤️ Favoriler | Beğenilen tarifleri kaydet |
| 📋 Tarih Geçmişi | Tüm tarifleri listele, ara, filtrele |
| 📥 PDF İndirme | Tarifi PDF olarak indir |
| 💾 SQLite | Kalıcı veri saklama |

---

## 🗃️ Veritabanı Şeması

| Alan | Tip | Açıklama |
|---|---|---|
| id | INTEGER PK | Otomatik artan |
| kullanici | TEXT | Kullanıcı adı |
| malzemeler | TEXT | Girilen malzemeler |
| olusturulan_tarif | TEXT (JSON) | Tam tarif içeriği |
| tarih | TEXT (ISO) | Oluşturma tarihi |
| favori | INTEGER | 0=Normal, 1=Favori |
