"""
wmTTS Ses Studyosu - Modern UI
==============================
Profesyonel ses kaydi, temizleme ve klonlama uygulamasi.
"""

import streamlit as st
from pathlib import Path

# Sayfa ayarlari
st.set_page_config(
    page_title="wmTTS Studyo",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Modern CSS stilleri
st.markdown("""
<style>
/* Ana gradient arkaplan */
.stApp {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
}

/* Hero section */
.hero-container {
    text-align: center;
    padding: 3rem 2rem;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 20px;
    margin-bottom: 2rem;
    box-shadow: 0 20px 60px rgba(102, 126, 234, 0.3);
}

.hero-title {
    font-size: 3.5rem;
    font-weight: 800;
    color: white;
    margin-bottom: 0.5rem;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
}

.hero-subtitle {
    font-size: 1.3rem;
    color: rgba(255,255,255,0.9);
    margin-bottom: 1.5rem;
}

.hero-badge {
    display: inline-block;
    background: rgba(255,255,255,0.2);
    padding: 0.5rem 1rem;
    border-radius: 50px;
    color: white;
    font-size: 0.9rem;
    margin-top: 1rem;
}

/* Ozellik kartlari */
.feature-card {
    background: linear-gradient(145deg, #1e1e30 0%, #252540 100%);
    border-radius: 16px;
    padding: 2rem;
    text-align: center;
    border: 1px solid rgba(102, 126, 234, 0.2);
    transition: all 0.3s ease;
    height: 100%;
    box-shadow: 0 10px 40px rgba(0,0,0,0.2);
}

.feature-card:hover {
    transform: translateY(-5px);
    border-color: rgba(102, 126, 234, 0.5);
    box-shadow: 0 20px 60px rgba(102, 126, 234, 0.2);
}

.feature-icon {
    font-size: 3rem;
    margin-bottom: 1rem;
}

.feature-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: #667eea;
    margin-bottom: 0.5rem;
}

.feature-desc {
    color: rgba(255,255,255,0.7);
    font-size: 0.95rem;
    line-height: 1.6;
}

.feature-number {
    display: inline-block;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: white;
    width: 30px;
    height: 30px;
    border-radius: 50%;
    line-height: 30px;
    font-weight: bold;
    margin-bottom: 0.5rem;
}

/* Arrow between cards */
.arrow-connector {
    display: flex;
    align-items: center;
    justify-content: center;
    color: #667eea;
    font-size: 2rem;
}

/* Dil kartlari */
.lang-container {
    background: linear-gradient(145deg, #1e1e30 0%, #252540 100%);
    border-radius: 16px;
    padding: 1.5rem;
    margin-top: 2rem;
    border: 1px solid rgba(102, 126, 234, 0.2);
}

.lang-title {
    color: #667eea;
    font-size: 1.2rem;
    font-weight: 600;
    margin-bottom: 1rem;
    text-align: center;
}

.lang-grid {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 0.5rem;
}

.lang-badge {
    background: rgba(102, 126, 234, 0.15);
    color: rgba(255,255,255,0.9);
    padding: 0.4rem 0.8rem;
    border-radius: 20px;
    font-size: 0.85rem;
    border: 1px solid rgba(102, 126, 234, 0.3);
    transition: all 0.2s ease;
}

.lang-badge:hover {
    background: rgba(102, 126, 234, 0.3);
    border-color: rgba(102, 126, 234, 0.5);
}

/* Basla butonu */
.start-button-container {
    text-align: center;
    margin: 2rem 0;
}

/* Footer */
.footer {
    text-align: center;
    padding: 2rem;
    color: rgba(255,255,255,0.5);
    font-size: 0.85rem;
    margin-top: 3rem;
}

.footer a {
    color: #667eea;
    text-decoration: none;
}

/* Progress indicator */
.progress-container {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 1rem;
    margin: 2rem 0;
}

.progress-step {
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

.progress-circle {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    color: white;
}

.progress-circle.active {
    background: linear-gradient(135deg, #667eea, #764ba2);
}

.progress-circle.inactive {
    background: rgba(255,255,255,0.1);
    color: rgba(255,255,255,0.5);
}

.progress-line {
    width: 60px;
    height: 3px;
    background: rgba(255,255,255,0.1);
}

/* Hide Streamlit branding */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)


def render_hero():
    """Hero section."""
    st.markdown("""
    <div class="hero-container">
        <div class="hero-title">🎙️ wmTTS Studyo</div>
        <div class="hero-subtitle">
            Profesyonel Ses Kaydi, Temizleme ve Klonlama
        </div>
        <div class="hero-badge">
            ✨ XTTS v2 ile 17 Dilde Ses Klonlama
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_progress():
    """Progress indicator."""
    st.markdown("""
    <div class="progress-container">
        <div class="progress-step">
            <div class="progress-circle active">1</div>
            <span style="color: white;">Kaydet</span>
        </div>
        <div class="progress-line"></div>
        <div class="progress-step">
            <div class="progress-circle active">2</div>
            <span style="color: white;">Temizle</span>
        </div>
        <div class="progress-line"></div>
        <div class="progress-step">
            <div class="progress-circle active">3</div>
            <span style="color: white;">Klonla</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_features():
    """Feature cards."""
    col1, col2, col3 = st.columns([1, 0.2, 1])

    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-number">1</div>
            <div class="feature-icon">🎤</div>
            <div class="feature-title">Ses Kaydet</div>
            <div class="feature-desc">
                Mikrofonunuzdan dogrudan kayit yapin veya
                mevcut ses dosyanizi yukleyin. WAV, MP3,
                FLAC formatlarini destekler.
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="arrow-connector">→</div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-number">2</div>
            <div class="feature-icon">🧹</div>
            <div class="feature-title">Sesi Temizle</div>
            <div class="feature-desc">
                DeepFilterNet AI ile profesyonel gurultu
                temizleme. De-essing, compression ve
                normalizasyon islemleri.
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Second row
    col1, col2, col3 = st.columns([0.5, 1, 0.5])

    with col1:
        st.markdown("""
        <div class="arrow-connector" style="transform: rotate(90deg); margin: 1rem 0;">→</div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="feature-card" style="margin-top: 1rem;">
            <div class="feature-number">3</div>
            <div class="feature-icon">🔊</div>
            <div class="feature-title">Ses Klonla</div>
            <div class="feature-desc">
                XTTS v2 ile sesinizi klonlayin. 17 farkli dilde
                dogal ses uretimi. Turkce tam destekli.
            </div>
        </div>
        """, unsafe_allow_html=True)


def render_languages():
    """Supported languages."""
    languages = [
        "🇹🇷 Turkce", "🇬🇧 English", "🇩🇪 Deutsch", "🇫🇷 Francais",
        "🇪🇸 Espanol", "🇮🇹 Italiano", "🇵🇹 Portugues", "🇵🇱 Polski",
        "🇷🇺 Russki", "🇳🇱 Nederlands", "🇨🇿 Cestina", "🇸🇦 Arabca",
        "🇨🇳 Zhongwen", "🇯🇵 Nihongo", "🇭🇺 Magyar", "🇰🇷 Hangugeo", "🇮🇳 Hindi"
    ]

    lang_badges = "".join([f'<span class="lang-badge">{lang}</span>' for lang in languages])

    st.markdown(f"""
    <div class="lang-container">
        <div class="lang-title">🌍 Desteklenen Diller</div>
        <div class="lang-grid">
            {lang_badges}
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_start_button():
    """Start button."""
    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🚀 BASLA", type="primary", use_container_width=True):
            st.switch_page("pages/1_🎤_Kaydet.py")

    st.markdown("""
    <p style="text-align: center; color: rgba(255,255,255,0.6); margin-top: 1rem;">
        Yan menuden de sayfalara erisebilirsiniz
    </p>
    """, unsafe_allow_html=True)


def render_footer():
    """Footer."""
    st.markdown("""
    <div class="footer">
        <p>wmTTS Studyo v1.0 | XTTS v2 + DeepFilterNet</p>
        <p>
            <a href="https://github.com/coqui-ai/TTS" target="_blank">XTTS</a> |
            <a href="https://github.com/Rikorose/DeepFilterNet" target="_blank">DeepFilterNet</a>
        </p>
    </div>
    """, unsafe_allow_html=True)


def main():
    """Ana sayfa."""
    render_hero()
    render_progress()

    st.markdown("<br>", unsafe_allow_html=True)

    render_features()
    render_languages()
    render_start_button()
    render_footer()


if __name__ == "__main__":
    main()
