# 🎙️ wmTTS - Profesyonel Ses Studyosu

<p align="center">
  <img src="https://img.shields.io/badge/wmTTS-v1.0.0-blue?style=for-the-badge&logo=python" alt="Version">
  <img src="https://img.shields.io/badge/License-Apache--2.0-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Python-3.10%2B-yellow?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-Cloud-red?style=for-the-badge&logo=streamlit" alt="Streamlit">
</p>

<p align="center">
  <b>Ses Kaydi | DeepFilterNet Temizleme | XTTS v2 Klonlama</b>
</p>

---

## 🌟 Ozellikler

| Ozellik | Aciklama |
|---------|----------|
| 🎤 **Ses Kaydi** | Tarayici uzerinden mikrofon kaydi veya dosya yukleme |
| 🧹 **AI Temizleme** | DeepFilterNet ile profesyonel gurultu temizleme |
| 🔊 **Ses Klonlama** | XTTS v2 ile 17 dilde ses klonlama |
| ☁️ **Cloud Ready** | Streamlit Cloud'a tek tikla deploy |
| 🌍 **17 Dil** | Turkce, Ingilizce, Almanca, Fransizca ve daha fazlasi |

---

## 🚀 Hizli Baslangic

### Online Demo (Streamlit Cloud)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://wmtts.streamlit.app)

### Lokal Kurulum

```bash
# Repoyu klonla
git clone https://github.com/username/wmtts.git
cd wmtts

# Bagimliliklari yukle
pip install -r requirements.txt

# Uygulamayi baslat
streamlit run streamlit_app.py
```

Tarayicida `http://localhost:8501` adresinden erisebilirsiniz.

---

## 📖 Kullanim

### 1️⃣ Ses Kaydet

- **Mikrofon:** Tarayicidan dogrudan kayit
- **Dosya:** WAV, MP3, FLAC yukleme (max 25MB)

### 2️⃣ Ses Temizle

- **DeepFilterNet:** AI tabanli gurultu temizleme
- **De-essing:** Sert 's' seslerini yumusatma
- **Compression:** Dinamik aralik kontrolu
- **Normalizasyon:** -3dB hedef seviye

### 3️⃣ Ses Klonla (XTTS v2)

- **Referans Ses:** Temizlenmis 10-30 saniyelik kayit
- **Metin:** Soyletmek istediginiz metin (max 500 karakter)
- **Dil:** 17 dil destegi

---

## 🌍 Desteklenen Diller

| Dil | Kod | Dil | Kod |
|-----|-----|-----|-----|
| 🇹🇷 Turkce | `tr` | 🇬🇧 English | `en` |
| 🇩🇪 Deutsch | `de` | 🇫🇷 Francais | `fr` |
| 🇪🇸 Espanol | `es` | 🇮🇹 Italiano | `it` |
| 🇵🇹 Portugues | `pt` | 🇵🇱 Polski | `pl` |
| 🇷🇺 Russki | `ru` | 🇳🇱 Nederlands | `nl` |
| 🇨🇿 Cestina | `cs` | 🇸🇦 Arabca | `ar` |
| 🇨🇳 Zhongwen | `zh-cn` | 🇯🇵 Nihongo | `ja` |
| 🇭🇺 Magyar | `hu` | 🇰🇷 Hangugeo | `ko` |
| 🇮🇳 Hindi | `hi` | | |

---

## ☁️ Streamlit Cloud Deploy

### 1. GitHub'a Push

```bash
git add .
git commit -m "wmTTS v1.0"
git push origin main
```

### 2. Streamlit Cloud

1. [share.streamlit.io](https://share.streamlit.io) adresine git
2. GitHub reposunu sec
3. Main file: `streamlit_app.py`
4. Deploy!

### 3. Secrets (Opsiyonel)

HuggingFace API rate limit icin:

```toml
# Settings > Secrets
HF_TOKEN = "hf_xxxxxxxxxxxxx"
```

---

## 🏗️ Proje Yapisi

```
wmtts/
├── streamlit_app.py        # Ana sayfa
├── pages/
│   ├── 1_🎤_Kaydet.py      # Ses kayit sayfasi
│   ├── 2_🧹_Temizle.py     # Temizleme sayfasi
│   └── 3_🔊_Klonla.py      # Klonlama sayfasi
├── .streamlit/
│   └── config.toml         # Tema ayarlari
├── src/wmtts/              # Python modulleri
│   ├── audio/              # Ses isleme
│   └── tts/                # XTTS engine
├── requirements.txt        # Bagimliliklar
├── requirements-cloud.txt  # Cloud optimize
└── packages.txt            # Sistem paketleri
```

---

## 🔧 CLI Kullanimi

```bash
# Streamlit GUI'yi baslat
wmtts gui

# Ses kaydi (30 saniye)
wmtts record -d 30 -o recording.wav

# Ses temizle
wmtts process -i recording.wav -o clean.wav

# Ses analizi
wmtts analyze -i clean.wav

# TTS uret
wmtts tts -t "Merhaba dunya!" -p clean.wav -o output.wav -l tr

# Ses cihazlarini listele
wmtts devices
```

---

## ⚙️ Teknik Detaylar

### XTTS API

wmTTS, XTTS v2 icin iki farkli backend destekler:

1. **HuggingFace Spaces API** (varsayilan)
   - Cloud deploy icin ideal
   - `gradio_client` ile baglanir
   - Rate limit olabilir

2. **Docker (Lokal)**
   - GPU destegi
   - Hizli uretim
   - `docker-compose up -d` ile baslat

### DeepFilterNet

- CPU modunda calisir (cloud uyumlu)
- 48kHz ornekleme hizi
- Gercek zamanli gurultu azaltma

---

## 📋 Gereksinimler

- Python 3.10+
- 2GB+ RAM
- Mikrofon (kayit icin)
- Internet (XTTS API icin)

---

## 🤝 Katkida Bulunma

1. Fork edin
2. Branch olusturun (`git checkout -b feature/yeni-ozellik`)
3. Commit edin (`git commit -m 'Yeni ozellik eklendi'`)
4. Push edin (`git push origin feature/yeni-ozellik`)
5. Pull Request olusturun

---

## 📄 Lisans

Apache License 2.0 - Detaylar icin `LICENSE` dosyasina bakin.

---

## 🙏 Tesekkurler

- [Coqui XTTS](https://github.com/coqui-ai/TTS) - Ses klonlama modeli
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) - AI gurultu temizleme
- [Streamlit](https://streamlit.io) - Web arayuzu

---

<p align="center">
  ⭐ Projeyi begendiyseniz yildiz vermeyi unutmayin!
</p>
