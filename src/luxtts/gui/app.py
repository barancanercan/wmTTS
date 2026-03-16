"""LuxTTS GUI - Modern Pipeline Arayüzü.

2 Aşamalı Sistem:
1. Ses Girişi → Temizleme → Kaydet
2. Referans Ses → TTS Üretimi
"""

import gradio as gr
import os
import shutil
from pathlib import Path
import numpy as np
import soundfile as sf
import threading
import time

from luxtts.audio import AudioProcessor, AudioRecorder
from luxtts.tts import LuxTTSEngine


TEMP_DIR = Path("temp")
TEMP_DIR.mkdir(exist_ok=True)

PROCESSED_DIR = Path("processed")
PROCESSED_DIR.mkdir(exist_ok=True)

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)


class LuxTTSApp:
    """LuxTTS Uygulama Sınıfı."""

    def __init__(self):
        self.processor = AudioProcessor()
        self.recorder = AudioRecorder()
        self.tts_engine = None
        self.current_prompt = None

    def save_temp(self, file_obj, filename):
        """Dosyayı geçici dizine kaydet."""
        if file_obj is None:
            return None
        dest = TEMP_DIR / filename
        if hasattr(file_obj, "path"):
            shutil.copy(file_obj.path, dest)
        else:
            shutil.copy(file_obj, dest)
        return str(dest)


lux_app = LuxTTSApp()


def update_status(msg, visible=True):
    """Durum mesajını güncelle."""
    return msg, visible


def upload_source(file_obj):
    """Kaynak ses dosyası yükle."""
    if file_obj is None:
        return None, "❌ Dosya yüklenmedi", gr.update(visible=False)

    path = lux_app.save_temp(file_obj, "source.wav")
    return path, "✅ Dosya yüklendi", gr.update(visible=True)


def start_recording(duration=30):
    """Kayıt başlat."""
    try:
        output_path = str(TEMP_DIR / "recording.wav")

        def record_thread():
            lux_app.recorder.record_duration(duration, output_path)

        thread = threading.Thread(target=record_thread)
        thread.start()

        return output_path, "🔴 Kayıt başladı... ({0}s)".format(duration)
    except Exception as e:
        return None, f"❌ Hata: {str(e)}"


def process_audio(
    input_path,
    remove_noise,
    remove_breaths,
    normalize,
    highpass,
    trim_silence,
):
    """Ses temizleme pipeline'ı."""
    if not input_path:
        return None, "❌ Lütfen ses dosyası seçin"

    try:
        output_path = str(PROCESSED_DIR / f"clean_{int(time.time())}.wav")

        audio, sr = lux_app.processor.load_audio(input_path)

        if remove_noise:
            noise_profile = audio[: int(sr * 0.5)]
            audio = lux_app.processor.reduce_noise(audio, noise_profile)

        if highpass:
            audio = lux_app.processor.apply_highpass_filter(audio, cutoff_freq=300)

        if remove_breaths:
            audio = lux_app.processor.detect_and_remove_breaths(audio)

        if trim_silence:
            audio = lux_app.processor.trim_silence(audio)

        if normalize:
            audio = lux_app.processor.normalize_audio(audio, target_db=-3.0)

        lux_app.processor.save_audio(audio, output_path)

        quality = lux_app.processor.analyze_quality(audio)
        report = f"""✅ **Temizleme Tamamlandı!**

| Metrik | Değer |
|--------|-------|
| Süre | {quality["duration"]:.2f}s |
| RMS | {quality["rms"]:.4f} |
| Peak | {quality["peak"]:.4f} |

📁 **Kayıt:** `{output_path}`"""

        return output_path, report

    except Exception as e:
        return None, f"❌ Hata: {str(e)}"


def analyze_audio(file_path):
    """Ses analizi."""
    if not file_path:
        return "📊 Ses dosyası seçin"

    try:
        audio, sr = lux_app.processor.load_audio(file_path)
        quality = lux_app.processor.analyze_quality(audio)

        snr_estimate = 20 * np.log10(quality["rms"] / (quality["peak"] * 0.01 + 1e-10))

        quality_score = "Mükemmel" if snr_estimate > 20 else "İyi" if snr_estimate > 10 else "Düşük"

        report = f"""## 📊 Ses Analizi

| Metrik | Değer |
|--------|-------|
| Süre | {quality["duration"]:.2f} saniye |
| Örnekleme | {sr} Hz |
| RMS | {quality["rms"]:.4f} |
| Peak | {quality["peak"]:.4f} |
| Dinamik Aralık | {quality["dynamic_range"]:.1f} dB |
| Tahmini SNR | {snr_estimate:.1f} dB |

**Kalite:** {quality_score} ({snr_estimate:.1f} dB)"""

        if snr_estimate < 15:
            report += "\n\n⚠️ **Öneri:** Ses kalitesi düşük. Temizleme işlemi önerilir."

        return report

    except Exception as e:
        return f"❌ Hata: {str(e)}"


def save_as_reference(processed_path):
    """İşlenmiş sesi referans olarak kaydet."""
    if not processed_path:
        return "❌ Önce ses temizleyin"

    ref_path = str(PROCESSED_DIR / "reference.wav")
    shutil.copy(processed_path, ref_path)
    lux_app.current_prompt = ref_path
    return f"✅ Referans kaydedildi: {ref_path}"


def use_existing_reference(file_obj):
    """Mevcut temiz sesi referans olarak kullan."""
    if not file_obj:
        return "❌ Dosya seçilmedi"

    path = lux_app.save_temp(file_obj, "reference.wav")
    lux_app.current_prompt = path
    return f"✅ Referans ayarlandı: {path}"


def generate_tts(
    text,
    reference_path,
    num_steps,
    t_shift,
    speed,
    device,
):
    """TTS üretimi."""
    if not text:
        return None, "❌ Lütfen metin girin"

    if not reference_path and not lux_app.current_prompt:
        return None, "❌ Lütfen referans ses seçin"

    prompt = reference_path or lux_app.current_prompt
    if hasattr(prompt, "path"):
        prompt = prompt.path

    try:
        output_path = str(OUTPUT_DIR / f"tts_{int(time.time())}.wav")

        engine = LuxTTSEngine(device=device)
        engine.text_to_speech(
            text=text,
            prompt_audio_path=prompt,
            output_path=output_path,
            num_steps=int(num_steps),
            t_shift=t_shift,
            speed=speed,
        )

        info = f"""✅ **Üretim Tamamlandı!**

📁 **Çıktı:** `{output_path}`

🔧 **Ayarlar:**
- Adım: {num_steps}
- T-Shift: {t_shift}
- Hız: {speed}
- Cihaz: {device}"""

        return output_path, info

    except Exception as e:
        return None, f"❌ Hata: {str(e)}"


def create_ui():
    """Modern UI oluştur."""

    with gr.Blocks(
        title="LuxTTS - Ses Eğitim Stüdyosu",
        theme=gr.themes.Soft(),
        css="""
        .main-header {text-align: center; padding: 20px;}
        .pipeline-section {border: 1px solid #e0e0e0; border-radius: 10px; padding: 15px; margin: 10px 0;}
        .step-indicator {font-weight: bold; color: #2563eb; margin-bottom: 10px;}
        .status-box {padding: 10px; border-radius: 5px; background: #f8f9fa;}
        """,
    ) as app:
        gr.Markdown(
            """
        # 🎙️ LuxTTS - Profesyonel Ses Eğitim Stüdyosu
        ### 2 Aşamalı Pipeline: Ses Temizleme → Ses Klonlama
        ---
        """,
            elem_classes="main-header",
        )

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 🔷 AŞAMA 1: Ses Girişi")

                with gr.Tab("📁 Dosya Yükle"):
                    source_file = gr.Audio(label="Ses Dosyası", type="filepath", sources=["upload"])

                with gr.Tab("🎙️ Mikrofon"):
                    gr.Markdown("Mikrofondan kayıt için ses cihazınızı seçin")
                    record_btn = gr.Button("🎙️ Kayıt Başlat", variant="primary")
                    recorded_audio = gr.Audio(label="Kaydedilen Ses")

                with gr.Tab("💾 Mevcut Temiz Ses"):
                    gr.Markdown("Zaten temizlenmiş sesiniz varsa buradan yükleyin")
                    clean_file = gr.Audio(label="Temiz Ses", type="filepath", sources=["upload"])

                analyze_btn = gr.Button("🔍 Analiz Et", variant="secondary")

            with gr.Column(scale=1):
                gr.Markdown("### 🔷 AŞAMA 2: Temizleme")

                with gr.Group():
                    gr.Markdown("**Temizleme Ayarları**")

                    noise_check = gr.Checkbox(
                        label="�降 Gürültü Azaltma", value=True, info="Arka plan gürültüsünü temizler"
                    )

                    breath_check = gr.Checkbox(label="💨 Nefes Temizleme", value=True, info="Nefes seslerini kaldırır")

                    normalize_check = gr.Checkbox(
                        label="📊 Normalizasyon", value=True, info="Ses seviyesini normalleştirir (-3dB)"
                    )

                    highpass_check = gr.Checkbox(
                        label="🎚️ High-Pass Filtre", value=True, info="300Hz altındaki frekansları keser"
                    )

                    trim_check = gr.Checkbox(
                        label="✂️ Sessizlik Kırpma", value=True, info="Baştaki ve sondaki sessizlikleri kaldırır"
                    )

                process_btn = gr.Button("🔧 Ses Temizle", variant="primary", size="lg")
                processed_audio = gr.Audio(label="Temizlenmiş Ses")
                process_status = gr.Markdown()

                with gr.Row():
                    save_ref_btn = gr.Button("💾 Referans Olarak Kaydet", variant="secondary")
                    use_direct_btn = gr.Button("➡️ Direkt Klonlamada Kullan", variant="secondary")

        gr.Markdown("---")

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 🔷 AŞAMA 3: Ses Klonlama")

                gr.Markdown("**Referans Ses**")
                prompt_audio = gr.Audio(label="Referans Ses (3+ saniye)", type="filepath")

                gr.Markdown("""
                💡 **İpucu:** 
                - Minimum 3 saniye referans ses
                - Daha uzun ve temiz = daha iyi sonuç
                - Farklı tonlarda örnekler daha iyi çalışır
                """)

            with gr.Column(scale=1):
                gr.Markdown("**Üretim Ayarları**")

                with gr.Row():
                    with gr.Column():
                        num_steps = gr.Slider(
                            minimum=1,
                            maximum=8,
                            value=4,
                            step=1,
                            label="Kalite (Adım)",
                            info="Daha yüksek = daha iyi kalite, daha yavaş",
                        )
                    with gr.Column():
                        t_shift = gr.Slider(
                            minimum=0.1,
                            maximum=2.0,
                            value=0.9,
                            step=0.1,
                            label="Ton (T-Shift)",
                            info="Düşük = daha derin, Yüksek = daha tiz",
                        )

                speed_slider = gr.Slider(
                    minimum=0.5, maximum=2.0, value=1.0, step=0.1, label="Hız", info="1.0 = normal hız"
                )

                device_dropdown = gr.Dropdown(
                    choices=["cuda", "cpu"], value="cuda", label="Cihaz", info="GPU daha hızlı"
                )

                text_input = gr.Textbox(
                    label="Metin", lines=4, placeholder="Üretilecek metni girin...", info="Türkçe veya İngilizce metin"
                )

                generate_btn = gr.Button("🔊 Ses Üret", variant="primary", size="lg")

                tts_output = gr.Audio(label="Üretilen Ses")
                tts_status = gr.Markdown()

        gr.Markdown("""
        ---
        ### 📝 Kullanım Talimatları
        
        **1. Ses Kaynağı Seçin:**
        - Dosya yükle veya mikrofondan kayıt yapın
        - Veya mevcut temiz sesinizi yükleyin
        
        **2. Ses Temizleyin (Opsiyonel):**
        - Gerekli temizleme seçeneklerini işaretleyin
        - "Ses Temizle" butonuna basın
        
        **3. Referans Kaydedin:**
        - Temizlenmiş sesi "Referans Olarak Kaydet" ile kaydedin
        
        **4. Ses Üretin:**
        - Referans ses seçin veya önceden kaydedileni kullanın
        - Metninizi yazın ve üretin!
        
        ---
        *LuxTTS - Profesyonel Ses Eğitim Stüdyosu v0.1*
        """)

        analyze_btn.click(analyze_audio, inputs=[source_file], outputs=[process_status])

        record_btn.click(
            start_recording, inputs=[gr.Number(value=30, label="Süre (saniye)")], outputs=[recorded_audio, record_btn]
        )

        process_btn.click(
            process_audio,
            inputs=[
                source_file,
                noise_check,
                breath_check,
                normalize_check,
                highpass_check,
                trim_check,
            ],
            outputs=[processed_audio, process_status],
        )

        save_ref_btn.click(save_as_reference, inputs=[processed_audio], outputs=[process_status])

        use_direct_btn.click(use_existing_reference, inputs=[processed_audio], outputs=[process_status])

        generate_btn.click(
            generate_tts,
            inputs=[
                text_input,
                prompt_audio,
                num_steps,
                t_shift,
                speed_slider,
                device_dropdown,
            ],
            outputs=[tts_output, tts_status],
        )

    return app


def main():
    """Başlat."""
    app = create_ui()
    app.launch(
        server_name="0.0.0.0",
        server_port=7861,
        show_error=True,
    )


if __name__ == "__main__":
    main()
