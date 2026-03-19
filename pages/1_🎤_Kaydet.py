"""
wmTTS - Ses Kaydet Sayfasi
==========================
Ses kaydi veya dosya yukleme.
"""

import streamlit as st
from audio_recorder_streamlit import audio_recorder
from pathlib import Path
import time

# Sayfa ayarlari
st.set_page_config(
    page_title="Ses Kaydet | wmTTS",
    page_icon="🎤",
    layout="wide"
)

# Dizinler
TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)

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

.record-card {
    background: linear-gradient(145deg, #1e1e30 0%, #252540 100%);
    border-radius: 16px;
    padding: 2rem;
    border: 1px solid rgba(102, 126, 234, 0.2);
    margin-bottom: 1rem;
}

.card-title {
    font-size: 1.3rem;
    font-weight: 600;
    color: #667eea;
    margin-bottom: 1rem;
}

.info-box {
    background: rgba(102, 126, 234, 0.1);
    border-left: 4px solid #667eea;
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

.step.inactive {
    background: rgba(255,255,255,0.1);
    color: rgba(255,255,255,0.5);
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Session state baslat."""
    if "recorded_audio" not in st.session_state:
        st.session_state.recorded_audio = None
    if "recorded_path" not in st.session_state:
        st.session_state.recorded_path = None
    if "cleaned_path" not in st.session_state:
        st.session_state.cleaned_path = None


init_session_state()


def save_audio_bytes(audio_bytes, filename):
    """Ses bytes'ini dosyaya kaydet."""
    if audio_bytes is None:
        return None

    path = str(TEMP_DIR / filename)
    with open(path, "wb") as f:
        f.write(audio_bytes)

    return path


def render_header():
    """Sayfa basligi."""
    st.markdown("""
    <div class="page-header">
        <div class="page-title">🎤 Ses Kaydet</div>
        <div class="page-subtitle">Mikrofondan kayit yapin veya dosya yukleyin</div>
    </div>
    """, unsafe_allow_html=True)


def render_progress():
    """Adim gostergesi."""
    st.markdown("""
    <div class="progress-steps">
        <div class="step active">1️⃣ Kaydet</div>
        <div class="step inactive">2️⃣ Temizle</div>
        <div class="step inactive">3️⃣ Klonla</div>
    </div>
    """, unsafe_allow_html=True)


def render_record_section():
    """Kayit bolumu."""
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="record-card">
            <div class="card-title">🎤 Mikrofondan Kaydet</div>
        </div>
        """, unsafe_allow_html=True)

        st.info("📌 Asagidaki butona tikla, konus, bitince tekrar tikla.")

        # Audio recorder
        audio_bytes = audio_recorder(
            text="Kayit icin tikla",
            recording_color="#e74c3c",
            neutral_color="#667eea",
            icon_size="2x",
            pause_threshold=120.0,  # 2 dakika max
        )

        if audio_bytes:
            st.audio(audio_bytes, format="audio/wav")
            st.session_state.recorded_audio = audio_bytes

            if st.button("💾 KAYDI KULLAN", type="primary", use_container_width=True, key="use_record"):
                with st.spinner("Kaydediliyor..."):
                    path = save_audio_bytes(
                        audio_bytes,
                        f"recording_{int(time.time())}.wav"
                    )
                    st.session_state.recorded_path = path
                    st.success(f"✅ Kaydedildi!")
                    st.rerun()

    with col2:
        st.markdown("""
        <div class="record-card">
            <div class="card-title">📁 Dosyadan Yukle</div>
        </div>
        """, unsafe_allow_html=True)

        uploaded = st.file_uploader(
            "Ses dosyasi sec (max 25MB)",
            type=["wav", "mp3", "flac", "ogg"],
            help="WAV, MP3, FLAC veya OGG dosyasi"
        )

        if uploaded:
            # Boyut kontrolu (25MB)
            if uploaded.size > 25 * 1024 * 1024:
                st.error("❌ Dosya cok buyuk! Maksimum 25MB.")
            else:
                st.audio(uploaded)

                if st.button("💾 DOSYAYI KULLAN", type="primary", use_container_width=True, key="use_upload"):
                    with st.spinner("Yukleniyor..."):
                        path = str(TEMP_DIR / f"upload_{int(time.time())}.wav")

                        with open(path, "wb") as f:
                            f.write(uploaded.read())

                        st.session_state.recorded_path = path
                        st.success(f"✅ Yuklendi!")
                        st.rerun()


def render_current_audio():
    """Mevcut ses goster."""
    if st.session_state.recorded_path:
        st.markdown("---")
        st.markdown("""
        <div class="success-box">
            <strong>✅ Ses Hazir!</strong>
        </div>
        """, unsafe_allow_html=True)

        st.audio(st.session_state.recorded_path)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🧹 TEMIZLEMEYE GEC →", type="primary", use_container_width=True):
                st.switch_page("pages/2_🧹_Temizle.py")

        st.markdown("<br>", unsafe_allow_html=True)

        # Sifirlama
        if st.button("🔄 Yeni Kayit", use_container_width=True):
            st.session_state.recorded_audio = None
            st.session_state.recorded_path = None
            st.session_state.cleaned_path = None
            st.rerun()


def render_tips():
    """Ipuclari."""
    with st.expander("💡 Kaliteli Kayit Icin Ipuclari"):
        st.markdown("""
        - **Sessiz ortam:** Arka plan gurultusu minimumda olmali
        - **Mikrofon mesafesi:** Agzinizdan 15-20cm uzakta tutun
        - **Net konusma:** Yavas ve net konusun
        - **Sure:** 10-30 saniye ideal (cok kisa veya uzun olmasin)
        - **Icterik:** Farkli cumle tonlamalari, duraklamalar kullanin
        - **Format:** WAV en iyi kaliteyi verir
        """)


def main():
    render_header()
    render_progress()
    render_record_section()
    render_current_audio()
    render_tips()


if __name__ == "__main__":
    main()
