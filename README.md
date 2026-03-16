# 🎙️ LuxTTS - Profesyonel Ses Eğitim Stüdyosu

<p align="center">
  <img src="https://img.shields.io/badge/LuxTTS-v0.1.0-blue?style=for-the-badge&logo=python" alt="Version">
  <img src="https://img.shields.io/badge/License-Apache--2.0-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Python-3.10%2B-yellow?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Gradio-6.0-orange?style=for-the-badge" alt="Gradio">
</p>

---

## 📝 Proje Hakkında

LuxTTS, **profesyonel ses eğitimi ve TTS (Text-to-Speech) ses klonlama** için geliştirilmiş kapsamlı bir Python uygulamasıdır. LuxTTS modelini kullanarak sesinizi klonlayabilir ve herhangi bir metni kendi sesinizden okutabilirsiniz.

### ✨ Özellikler

| Modül | Özellikler |
|--------|-------------|
| **🎙️ Ses Kaydı** | Mikrofon kaydı, dosya yükleme |
| **🔧 Ses Temizleme** | Gürültü azaltma, nefes temizleme, normalizasyon, high-pass filtre, sessizlik kırpma |
| **🔊 Ses Klonlama** | LuxTTS modeli ile 48kHz kalitesinde ses üretimi |
| **📊 Ses Analizi** | SNR, RMS, Peak, dinamik aralık analizi |

---

## 🏗️ Sistem Mimarisi

```
┌─────────────────────────────────────────────────────────────────────┐
│                        LUXTTS PIPELINE                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│   ┌──────────────┐      ┌──────────────┐      ┌──────────────┐    │
│   │   SES GİRİŞ │ ───► │   TEMİZLEME  │ ───► │   KAYDET    │    │
│   │  (Kayıt/Dosya)     │   Pipeline   │      │  Referans   │    │
│   └──────────────┘      └──────────────┘      └──────────────┘    │
│                                                     │               │
│                                                     ▼               │
│   ┌──────────────┐      ┌──────────────┐      ┌──────────────┐    │
│   │    TTS       │ ◄──── │   REFERANS  │      │    OUTPUT   │    │
│   │  Üretim      │       │    SES       │ ───► │   (.wav)    │    │
│   └──────────────┘      └──────────────┘      └──────────────┘    │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Kurulum

### Gereksinimler

- Python 3.10+
- NVIDIA GPU (TTS için önerilir, CPU destekli)
- 8GB+ RAM
- Mikrofon (ses kaydı için)

### Adım Adım Kurulum

```bash
# Repoyu klonla
git clone https://github.com/barancanercan/luxtts-ses-studyosu.git
cd luxtts-ses-studyosu

# Bağımlılıkları yükle
pip install -e .

# veya requirements.txt ile
pip install -r requirements.txt

# Linacodec kurulumu (zorunlu)
pip install git+https://github.com/ysharma3501/LinaCodec.git
```

---

## 💻 Kullanım

### 1. GUI Arayüzü (Önerilen)

```bash
luxtts gui
```

Tarayıcıda `http://localhost:7861` adresinden arayüze erişebilirsiniz.

### 2. CLI Komutları

```bash
# Ses cihazlarını listele
luxtts devices

# Ses kaydı yap (30 saniye)
luxtts record -d 30 -o recordings/voice.wav

# Ses dosyasını işle
luxtts process -i recordings/voice.wav -o processed/clean_voice.wav

# Ses analizi
luxtts analyze -i processed/clean_voice.wav

# Metinden ses üret
luxtts tts -t "Merhaba dünya!" -p processed/clean_voice.wav -o output/result.wav
```

---

## 📖 Pipeline Kullanımı

### Aşama 1: Ses Kaydı & Temizleme

1. **Ses Kaynağı:**
   - Dosya yükle (wav/mp3/flac)
   - Mikrofondan kayıt yap
   - Mevcut temiz sesinizi yükleyin

2. **Temizleme Seçenekleri:**
   - ✅ Gürültü Azaltma - Arka plan gürültüsünü temizler
   - ✅ Nefes Temizleme - Nefes seslerini kaldırır
   - ✅ Normalizasyon - Ses seviyesini -3dB'ye normalize eder
   - ✅ High-Pass Filtre - 300Hz altındaki frekansları keser
   - ✅ Sessizlik Kırpma - Baştaki/sondaki sessizlikleri kaldırır

3. **Referans Kaydet:** Temizlenmiş sesi referans olarak kaydedin

### Aşama 2: Ses Klonlama

1. **Referans Ses:** En az 3 saniyelik temiz ses
2. **Metin Girin:** Üretmek istediğiniz metin
3. **Ayarlar:**
   - Kalite (Adım): 1-8 (daha yüksek = daha iyi)
   - Ton (T-Shift): 0.1-2.0
   - Hız: 0.5-2.0

---

## ⚙️ Yapılandırma

`.env` dosyası oluşturun:

```bash
# .env.example dosyasını kopyalayın
cp .env.example .env
```

```env
# Ses Ayarları
SAMPLE_RATE=48000
DEFAULT_VOICE=en-US-AriaNeural

# İşleme Ayarları
NOISE_REDUCTION=true
REMOVE_BREATHS=true
NORMALIZE_AUDIO=true
HIGH_PASS_FILTER=true
TRIM_SILENCE=true

# TTS Ayarları
DEVICE=cuda
NUM_STEPS=4
T_SHIFT=0.9
SPEED=1.0
```

---

## 📁 Proje Yapısı

```
luxtts/
├── src/
│   └── luxtts/
│       ├── audio/          # Ses işleme modülleri
│       │   ├── processor.py    # Ses temizleme
│       │   └── recorder.py    # Ses kaydı
│       ├── tts/            # TTS motoru
│       │   └── engine.py
│       ├── gui/            # Gradio arayüzü
│       │   └── app.py
│       ├── cli.py          # Komut satırı
│       └── __init__.py
├── zipvoice/              # LuxTTS modeli
├── tests/                 # Testler
├── docs/                  # Dokümantasyon
├── .env.example
├── pyproject.toml
└── README.md
```

---

## 🔧 Geliştirme

### Test Çalıştırma

```bash
pytest tests/
```

### Lint Kontrolü

```bash
ruff check src/
mypy src/
```

---

## 📋 Gereksinimler

Ana bağımlılıklar:

- `torch>=2.0.0`
- `gradio>=6.0.0`
- `librosa>=0.10.0`
- `noisereduce>=3.0.0`
- `scipy>=1.11.0`
- `soundfile>=0.12.0`
- `sounddevice>=0.4.0`

Tam liste için `requirements.txt` dosyasına bakın.

---

## 🤝 Katkıda Bulunma

1. Fork edin
2. Branch oluşturun (`git checkout -b feature/ozellik`)
3. Değişiklikleri commit edin (`git commit -m 'Yeni özellik eklendi'`)
4. Push edin (`git push origin feature/ozellik`)
5. Pull Request oluşturun

---

## 📄 Lisans

Apache License 2.0 - Detaylar için `LICENSE` dosyasına bakın.

---

## 🙏 Teşekkürler

- [ysharma3501/LuxTTS](https://github.com/ysharma3501/LuxTTS) - TTS Modeli
- [ZipVoice](https://github.com/k2-fsa/ZipVoice) - Mimari
- [Vocos](https://github.com/gemelo-ai/vocos.git) - Vocoder

---

<p align="center">
  ⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın!
</p>
