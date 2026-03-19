"""
wmTTS - Ses Temizle Sayfasi
===========================
DeepFilterNet ile profesyonel ses temizleme.
"""

import streamlit as st
from pathlib import Path
import time
import os

# Sayfa ayarlari
st.set_page_config(
    page_title="Ses Temizle | wmTTS",
    page_icon="🧹",
    layout="wide"
)

# Dizinler
TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)
PROCESSED_DIR = Path("processed")
PROCESSED_DIR.mkdir(exist_ok=True)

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

.metric-card {
    background: rgba(102, 126, 234, 0.1);
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
}

.metric-value {
    font-size: 1.5rem;
    font-weight: 700;
    color: #667eea;
}

.metric-label {
    font-size: 0.85rem;
    color: rgba(255,255,255,0.7);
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


@st.cache_resource
def get_processor():
    """Audio processor - cached."""
    try:
        from wmtts.audio import AudioProcessor
        return AudioProcessor()
    except ImportError:
        return None


def process_audio_file(input_path, use_deep_denoise, remove_breath, use_deessing, use_compression):
    """Ses temizleme pipeline."""
    processor = get_processor()

    if processor is None:
        # Fallback: sadece dosyayi kopyala
        import shutil
        output_path = str(PROCESSED_DIR / f"clean_{int(time.time())}.wav")
        shutil.copy(input_path, output_path)
        return output_path, 0, 0, {
            "quality_score": "N/A",
            "rms_db": 0,
            "peak_db": 0,
            "dynamic_range": 0,
            "estimated_snr": 0,
            "clipping_percent": 0
        }

    output_path = str(PROCESSED_DIR / f"clean_{int(time.time())}.wav")

    result = processor.process_for_voice_cloning(
        input_path=input_path,
        output_path=output_path,
        use_deep_denoise=use_deep_denoise,
        use_spectral_denoise=False,
        highpass_freq=80,
        apply_deessing=use_deessing,
        apply_compression=use_compression,
        normalize_method="peak",
        target_db=-3.0,
        trim_silence=True,
        remove_breaths=remove_breath,
    )

    return output_path, result["original_duration"], result["processed_duration"], result


def render_header():
    """Sayfa basligi."""
    st.markdown("""
    <div class="page-header">
        <div class="page-title">🧹 Ses Temizle</div>
        <div class="page-subtitle">DeepFilterNet AI ile profesyonel gurultu temizleme</div>
    </div>
    """, unsafe_allow_html=True)


def render_progress():
    """Adim gostergesi."""
    has_audio = st.session_state.recorded_path is not None

    st.markdown(f"""
    <div class="progress-steps">
        <div class="step {'done' if has_audio else 'inactive'}">1️⃣ Kaydet {'✓' if has_audio else ''}</div>
        <div class="step active">2️⃣ Temizle</div>
        <div class="step inactive">3️⃣ Klonla</div>
    </div>
    """, unsafe_allow_html=True)


def render_source_audio():
    """Kaynak ses goster."""
    if not st.session_state.recorded_path:
        st.markdown("""
        <div class="warning-box">
            ⚠️ <strong>Once ses kaydet!</strong><br>
            Kayit sayfasina donmek icin asagidaki butona tikla.
        </div>
        """, unsafe_allow_html=True)

        if st.button("🎤 Kayit Sayfasina Don", type="primary"):
            st.switch_page("pages/1_🎤_Kaydet.py")
        return False

    st.markdown("""
    <div class="settings-card">
        <div class="card-title">📁 Kaynak Ses</div>
    </div>
    """, unsafe_allow_html=True)

    st.audio(st.session_state.recorded_path)
    return True


def render_settings():
    """Temizleme ayarlari."""
    st.markdown("""
    <div class="settings-card">
        <div class="card-title">⚙️ Temizleme Ayarlari</div>
    </div>
    """, unsafe_allow_html=True)

    # Cloud uyarisi
    is_cloud = os.environ.get("STREAMLIT_SHARING_MODE") or os.environ.get("IS_STREAMLIT_CLOUD")
    if is_cloud:
        st.info("☁️ Cloud modunda calisiyorsunuz. DeepFilterNet CPU'da calisacak (biraz yavas olabilir).")

    col1, col2 = st.columns(2)

    with col1:
        use_deep_denoise = st.checkbox(
            "🤖 AI Gurultu Temizleme (DeepFilterNet)",
            value=True,
            help="Deep learning ile gurultu temizleme - en etkili yontem"
        )
        use_deessing = st.checkbox(
            "🎤 De-essing",
            value=True,
            help="Sert 's' ve 'sh' seslerini yumusatir"
        )

    with col2:
        use_compression = st.checkbox(
            "📊 Compression + Normalize",
            value=True,
            help="Dinamik aralik kontrolu ve ses seviyesi normalizasyonu"
        )
        remove_breath = st.checkbox(
            "💨 Nefes Azaltma",
            value=False,
            help="Nefes seslerini azaltir (genelde gerekli degil)"
        )

    return use_deep_denoise, use_deessing, use_compression, remove_breath


def render_process_button(use_deep_denoise, use_deessing, use_compression, remove_breath):
    """Temizle butonu."""
    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("🧹 TEMIZLE", type="primary", use_container_width=True):
        with st.spinner("Profesyonel temizleme yapiliyor..."):
            try:
                progress = st.progress(0, text="Baslatiliyor...")

                progress.progress(10, text="Dosya yukleniyor...")

                if use_deep_denoise:
                    progress.progress(30, text="AI Gurultu Temizleme (DeepFilterNet)...")

                progress.progress(50, text="Filtreler uygulaniyor...")

                cleaned_path, orig_dur, final_dur, quality = process_audio_file(
                    st.session_state.recorded_path,
                    use_deep_denoise,
                    remove_breath,
                    use_deessing,
                    use_compression
                )

                progress.progress(90, text="Kaydediliyor...")

                st.session_state.cleaned_path = cleaned_path

                progress.progress(100, text="Tamamlandi!")

                # Sonuc goster
                st.markdown("""
                <div class="success-box">
                    <strong>✅ Profesyonel Temizleme Tamamlandi!</strong>
                </div>
                """, unsafe_allow_html=True)

                # Metrikler
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{orig_dur:.1f}s</div>
                        <div class="metric-label">Orijinal Sure</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{final_dur:.1f}s</div>
                        <div class="metric-label">Temiz Sure</div>
                    </div>
                    """, unsafe_allow_html=True)
                with col3:
                    st.markdown(f"""
                    <div class="metric-card">
                        <div class="metric-value">{quality.get('quality_score', 'N/A')}</div>
                        <div class="metric-label">Kalite</div>
                    </div>
                    """, unsafe_allow_html=True)

                # Kalite raporu
                with st.expander("📊 Detayli Kalite Raporu"):
                    st.markdown(f"""
                    | Metrik | Deger |
                    |--------|-------|
                    | RMS Seviye | {quality.get('rms_db', 0):.1f} dB |
                    | Peak Seviye | {quality.get('peak_db', 0):.1f} dB |
                    | Dinamik Aralik | {quality.get('dynamic_range', 0):.1f} dB |
                    | Tahmini SNR | {quality.get('estimated_snr', 0):.1f} dB |
                    | Clipping | {quality.get('clipping_percent', 0):.2f}% |
                    """)

                    snr = quality.get('estimated_snr', 0)
                    if snr > 30:
                        st.success("🎯 SNR > 30dB - Ses klonlama icin ideal!")
                    elif snr > 20:
                        st.info("👍 SNR > 20dB - Iyi kalite")
                    elif snr > 0:
                        st.warning("⚠️ SNR < 20dB - Kaynak ses kalitesi dusuk olabilir")

                st.audio(cleaned_path)

                # Indirme butonu
                with open(cleaned_path, "rb") as f:
                    st.download_button(
                        "⬇️ Temiz Sesi Indir",
                        f,
                        file_name="temiz_ses.wav",
                        mime="audio/wav"
                    )

                st.rerun()

            except Exception as e:
                st.error(f"❌ Hata: {e}")
                st.exception(e)


def render_cleaned_audio():
    """Temizlenmis ses goster."""
    if st.session_state.cleaned_path:
        st.markdown("---")
        st.markdown("""
        <div class="success-box">
            <strong>✅ Temiz Ses Hazir!</strong>
        </div>
        """, unsafe_allow_html=True)

        st.audio(st.session_state.cleaned_path)

        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔊 KLONLAMAYA GEC →", type="primary", use_container_width=True):
                st.switch_page("pages/3_🔊_Klonla.py")

        # Indirme
        with open(st.session_state.cleaned_path, "rb") as f:
            st.download_button(
                "⬇️ Temiz Sesi Indir",
                f,
                file_name="temiz_ses.wav",
                mime="audio/wav",
                use_container_width=True
            )


def main():
    render_header()
    render_progress()

    if render_source_audio():
        use_deep_denoise, use_deessing, use_compression, remove_breath = render_settings()
        render_process_button(use_deep_denoise, use_deessing, use_compression, remove_breath)

    render_cleaned_audio()


if __name__ == "__main__":
    main()
