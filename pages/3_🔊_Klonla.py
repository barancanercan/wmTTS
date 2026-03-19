"""
wmTTS - Ses Klonla Sayfasi
==========================
XTTS v2 ile ses klonlama (HuggingFace Spaces API).
"""

import streamlit as st
from pathlib import Path
import time
import os

# Sayfa ayarlari
st.set_page_config(
    page_title="Ses Klonla | wmTTS",
    page_icon="🔊",
    layout="wide"
)

# Dizinler
TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)
OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Modern CSS
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
}

.page-header {
    text-align: center;
    padding: 2rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 16px;
    margin-bottom: 2rem;
    box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
}

.page-title {
    font-size: 2.5rem;
    font-weight: 700;
    color: white;
    margin: 0;
}

.page-subtitle {
    color: rgba(255,255,255,0.8);
    margin-top: 0.5rem;
}

.settings-card {
    background: linear-gradient(145deg, #1e1e30 0%, #252540 100%);
    border-radius: 16px;
    padding: 1.5rem;
    border: 1px solid rgba(102, 126, 234, 0.2);
    margin-bottom: 1rem;
}

.card-title {
    font-size: 1.2rem;
    font-weight: 600;
    color: #667eea;
    margin-bottom: 1rem;
}

.progress-steps {
    display: flex;
    justify-content: center;
    gap: 2rem;
    margin-bottom: 2rem;
}

.step {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    border-radius: 20px;
    font-size: 0.9rem;
}

.step.active {
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
}

.step.done {
    background: rgba(46, 204, 113, 0.2);
    color: #2ecc71;
}

.step.inactive {
    background: rgba(255,255,255,0.1);
    color: rgba(255,255,255,0.5);
}

.warning-box {
    background: rgba(241, 196, 15, 0.1);
    border-left: 4px solid #f1c40f;
    padding: 1rem;
    border-radius: 0 8px 8px 0;
    margin: 1rem 0;
}

.success-box {
    background: rgba(46, 204, 113, 0.1);
    border-left: 4px solid #2ecc71;
    padding: 1rem;
    border-radius: 0 8px 8px 0;
    margin: 1rem 0;
}

.info-box {
    background: rgba(102, 126, 234, 0.1);
    border-left: 4px solid #667eea;
    padding: 1rem;
    border-radius: 0 8px 8px 0;
    margin: 1rem 0;
}

.char-counter {
    text-align: right;
    font-size: 0.85rem;
    color: rgba(255,255,255,0.6);
}

.char-counter.warning {
    color: #f1c40f;
}

.char-counter.error {
    color: #e74c3c;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Session state baslat."""
    if "recorded_path" not in st.session_state:
        st.session_state.recorded_path = None
    if "cleaned_path" not in st.session_state:
        st.session_state.cleaned_path = None


init_session_state()


def get_xtts_engine():
    """XTTS engine al (HuggingFace Spaces API destekli)."""
    try:
        from wmtts.tts.engine import XTTSEngine
        return XTTSEngine()
    except ImportError:
        return None


def generate_speech_hf(text, ref_path, language, speed):
    """HuggingFace Spaces API ile ses uret."""
    try:
        from gradio_client import Client, handle_file

        # XTTS public space
        client = Client("coqui/xtts")

        output_path = str(OUTPUT_DIR / f"tts_{int(time.time())}.wav")

        result = client.predict(
            prompt=text,
            language=language,
            audio_file_pth=handle_file(ref_path),
            mic_file_path=None,
            use_mic=False,
            voice_cleanup=False,
            no_lang_auto_detect=True,
            agree=True,
            api_name="/predict"
        )

        # Result genellikle (audio_path, text) tuple'i doner
        if isinstance(result, tuple):
            result_audio = result[0]
        else:
            result_audio = result

        # Dosyayi kopyala
        import shutil
        shutil.copy(result_audio, output_path)

        return output_path

    except Exception as e:
        raise RuntimeError(f"HuggingFace API hatasi: {e}")


def generate_speech_docker(text, ref_path, language, speed):
    """Docker API ile ses uret."""
    engine = get_xtts_engine()

    if engine is None or not engine.is_available():
        raise RuntimeError("Docker servisi calismiyor. HuggingFace API'yi deneyin.")

    output_path = str(OUTPUT_DIR / f"tts_{int(time.time())}.wav")

    engine.text_to_speech(
        text=text,
        speaker_wav_path=ref_path,
        output_path=output_path,
        language=language,
        speed=speed,
    )

    return output_path


def check_api_mode():
    """API modunu kontrol et."""
    # 1. Docker kontrol
    engine = get_xtts_engine()
    if engine and engine.is_available():
        return "docker", "✅ Docker XTTS servisi aktif"

    # 2. HuggingFace API kontrol
    try:
        from gradio_client import Client
        # Sadece client olusturup kontrol et
        return "huggingface", "☁️ HuggingFace Spaces API kullanilacak"
    except ImportError:
        pass

    return None, "❌ XTTS API bulunamadi"


def render_header():
    """Sayfa basligi."""
    st.markdown("""
    <div class="page-header">
        <div class="page-title">🔊 Ses Klonla</div>
        <div class="page-subtitle">XTTS v2 ile 17 dilde dogal ses klonlama</div>
    </div>
    """, unsafe_allow_html=True)


def render_progress():
    """Adim gostergesi."""
    has_audio = st.session_state.recorded_path is not None
    has_clean = st.session_state.cleaned_path is not None

    st.markdown(f"""
    <div class="progress-steps">
        <div class="step {'done' if has_audio else 'inactive'}">1️⃣ Kaydet {'✓' if has_audio else ''}</div>
        <div class="step {'done' if has_clean else 'inactive'}">2️⃣ Temizle {'✓' if has_clean else ''}</div>
        <div class="step active">3️⃣ Klonla</div>
    </div>
    """, unsafe_allow_html=True)


def render_api_status():
    """API durumu goster."""
    api_mode, status_msg = check_api_mode()

    if api_mode == "docker":
        st.success(status_msg)
    elif api_mode == "huggingface":
        st.info(status_msg)
    else:
        st.error(status_msg)
        st.markdown("""
        **Cozum:**
        1. `pip install gradio_client` ile HuggingFace client yukleyin
        2. Veya `docker-compose up -d` ile lokal XTTS baslatin
        """)
        return None

    return api_mode


def render_reference_audio():
    """Referans ses secimi."""
    st.markdown("""
    <div class="settings-card">
        <div class="card-title">🎯 Referans Ses</div>
    </div>
    """, unsafe_allow_html=True)

    ref_path = None

    ref_source = st.radio(
        "Referans kaynagi",
        ["Temizlenmis sesi kullan", "Ham kaydi kullan", "Baska dosya yukle"],
        horizontal=True
    )

    if ref_source == "Temizlenmis sesi kullan":
        if st.session_state.cleaned_path:
            ref_path = st.session_state.cleaned_path
            st.success(f"✅ Temiz ses secildi")
            st.audio(ref_path)
        else:
            st.warning("⚠️ Temizlenmis ses yok. Temizle sayfasini kullanin veya baska secim yapin.")
    elif ref_source == "Ham kaydi kullan":
        if st.session_state.recorded_path:
            ref_path = st.session_state.recorded_path
            st.info("📁 Ham kayit secildi (temizlenmemis)")
            st.audio(ref_path)
        else:
            st.warning("⚠️ Kayit yok. Kaydet sayfasindan baslayın.")
    else:
        ref_upload = st.file_uploader(
            "Referans ses yukle (max 25MB)",
            type=["wav", "mp3", "flac"],
            key="ref_upload"
        )
        if ref_upload:
            if ref_upload.size > 25 * 1024 * 1024:
                st.error("❌ Dosya cok buyuk! Maksimum 25MB.")
            else:
                ref_path = str(TEMP_DIR / f"ref_{int(time.time())}.wav")
                with open(ref_path, "wb") as f:
                    f.write(ref_upload.read())
                st.audio(ref_path)

    return ref_path


def render_text_input():
    """Metin girisi."""
    st.markdown("""
    <div class="settings-card">
        <div class="card-title">📝 Soylenecek Metin</div>
    </div>
    """, unsafe_allow_html=True)

    text = st.text_area(
        "Metin",
        placeholder="Merhaba, ben yapay zeka ile olusturulmus bir ses klonuyum. Sesinizi cok iyi taklit edebiliyorum!",
        height=120,
        max_chars=500,
        label_visibility="collapsed"
    )

    # Karakter sayaci
    if text:
        char_count = len(text)
        if char_count > 300:
            st.markdown(f"""
            <div class="char-counter error">⚠️ {char_count}/500 karakter (uzun metin yavas islenebilir)</div>
            """, unsafe_allow_html=True)
        elif char_count > 200:
            st.markdown(f"""
            <div class="char-counter warning">{char_count}/500 karakter</div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="char-counter">{char_count}/500 karakter</div>
            """, unsafe_allow_html=True)

    return text


def render_settings():
    """Uretim ayarlari."""
    st.markdown("""
    <div class="settings-card">
        <div class="card-title">⚙️ Uretim Ayarlari</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        language = st.selectbox(
            "Dil",
            ["tr", "en", "de", "fr", "es", "it", "pt", "pl", "ru", "nl", "cs", "ar", "zh-cn", "ja", "hu", "ko", "hi"],
            format_func=lambda x: {
                "tr": "🇹🇷 Turkce",
                "en": "🇬🇧 English",
                "de": "🇩🇪 Deutsch",
                "fr": "🇫🇷 Francais",
                "es": "🇪🇸 Espanol",
                "it": "🇮🇹 Italiano",
                "pt": "🇵🇹 Portugues",
                "pl": "🇵🇱 Polski",
                "ru": "🇷🇺 Russki",
                "nl": "🇳🇱 Nederlands",
                "cs": "🇨🇿 Cestina",
                "ar": "🇸🇦 Arabca",
                "zh-cn": "🇨🇳 Zhongwen",
                "ja": "🇯🇵 Nihongo",
                "hu": "🇭🇺 Magyar",
                "ko": "🇰🇷 Hangugeo",
                "hi": "🇮🇳 Hindi",
            }.get(x, x)
        )

    with col2:
        speed = st.slider("Konusma Hizi", 0.5, 2.0, 1.0, 0.1, help="1.0 = normal hiz")

    return language, speed


def render_generate_button(api_mode, ref_path, text, language, speed):
    """Uret butonu."""
    st.markdown("<br>", unsafe_allow_html=True)

    can_generate = ref_path is not None and text and len(text.strip()) > 0

    if st.button("🔊 SES URET", type="primary", use_container_width=True, disabled=not can_generate):
        if not ref_path:
            st.error("❌ Referans ses secin!")
            return
        if not text:
            st.error("❌ Metin girin!")
            return

        with st.spinner("Ses uretiliyor... (Bu islem 30-60 saniye surebilir)"):
            try:
                progress = st.progress(0, text="Hazirlaniyor...")

                progress.progress(20, text="Referans ses isleniyor...")

                progress.progress(40, text="XTTS modeli calisiyor...")

                # API moduna gore uret
                if api_mode == "docker":
                    output_path = generate_speech_docker(text, ref_path, language, speed)
                else:
                    progress.progress(50, text="HuggingFace API'ye baglaniliyor...")
                    output_path = generate_speech_hf(text, ref_path, language, speed)

                progress.progress(90, text="Sonuc aliniyor...")

                progress.progress(100, text="Tamamlandi!")

                # Sonuc goster
                st.markdown("""
                <div class="success-box">
                    <strong>✅ Ses Uretildi!</strong>
                </div>
                """, unsafe_allow_html=True)

                st.audio(output_path)

                # Indirme butonu
                with open(output_path, "rb") as f:
                    st.download_button(
                        "⬇️ Sesi Indir",
                        f,
                        file_name="klonlanmis_ses.wav",
                        mime="audio/wav",
                        use_container_width=True
                    )

            except Exception as e:
                st.error(f"❌ Hata: {e}")
                with st.expander("Hata detaylari"):
                    st.exception(e)

                # Alternatif oneriler
                if "API" in str(e) or "connection" in str(e).lower():
                    st.info("""
                    **Alternatif cozumler:**
                    - Internet baglantinizi kontrol edin
                    - Birkaç dakika bekleyip tekrar deneyin
                    - HuggingFace Spaces sunucusu mesgul olabilir
                    """)


def render_tips():
    """Ipuclari."""
    with st.expander("💡 Kaliteli Sonuc Icin Ipuclari"):
        st.markdown("""
        **Referans Ses:**
        - 10-30 saniye arasi ideal
        - Temiz, gurultusuz kayit
        - Net ve dogal konusma

        **Metin:**
        - Kisa cumleler daha iyi sonuc verir
        - Noktalama isaretlerine dikkat edin
        - Karmasik kelimelerden kacinin

        **Dil:**
        - Referans ses ve metin dili uyumlu olmali
        - Turkce icin Turkce referans kullanin
        """)


def main():
    render_header()
    render_progress()

    api_mode = render_api_status()

    if api_mode:
        ref_path = render_reference_audio()
        text = render_text_input()
        language, speed = render_settings()
        render_generate_button(api_mode, ref_path, text, language, speed)
        render_tips()


if __name__ == "__main__":
    main()
