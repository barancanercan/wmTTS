"""wmTTS CLI - Komut Satiri Arayuzu.

Ses kaydi, temizleme ve TTS klonlama icin CLI.
"""

import argparse
from pathlib import Path
from wmtts.audio import AudioProcessor, AudioRecorder, list_audio_devices
from wmtts.tts import XTTSEngine


def setup_directories():
    """Gerekli dizinleri olustur."""
    dirs = ["temp", "processed", "output"]
    for d in dirs:
        Path(d).mkdir(exist_ok=True)


def record_voice(duration: int, output: str):
    """Ses kaydi yap."""
    print(f"\n🎙️ {duration} saniye kayit basliyor...")
    print("Konusmaya hazir ol!")

    recorder = AudioRecorder()
    audio = recorder.record_duration(duration, output)

    print(f"✅ Kayit tamamlandi: {output}")
    return output


def process_audio(input_file: str, output_file: str, remove_breaths: bool = True):
    """Ses dosyasini isle."""
    print(f"\n🔧 Ses isleniyor: {input_file}")

    processor = AudioProcessor()
    result = processor.process_full_pipeline(
        input_file,
        output_file,
        remove_breaths=remove_breaths,
    )

    print(f"✅ Islem tamamlandi: {output_file}")
    print(f"   Orijinal sure: {result['original_duration']:.2f}s")
    print(f"   Islenmis sure: {result['processed_duration']:.2f}s")
    print(f"   RMS: {result['rms']:.4f}")
    print(f"   Peak: {result['peak']:.4f}")


def analyze_audio(input_file: str):
    """Ses dosyasini analiz et."""
    processor = AudioProcessor()
    audio, sr = processor.load_audio(input_file)
    quality = processor.analyze_quality(audio)

    print(f"\n📊 Ses Analizi: {input_file}")
    print(f"   Sure: {quality['duration']:.2f}s")
    print(f"   Ornekleme hizi: {quality['sample_rate']}Hz")
    print(f"   RMS: {quality['rms']:.4f}")
    print(f"   Peak: {quality['peak']:.4f}")
    print(f"   Dinamik aralik: {quality['dynamic_range']:.2f}dB")


def generate_speech(
    text: str,
    prompt_audio: str,
    output: str,
    language: str = "tr",
):
    """Metinden ses uret."""
    print(f"\n🔊 Ses uretiliyor...")
    print(f"   Referans: {prompt_audio}")
    print(f"   Metin: {text[:50]}...")

    engine = XTTSEngine()
    engine.text_to_speech(text, prompt_audio, output, language=language)

    print(f"✅ Ses uretildi: {output}")


def start_gui():
    """Streamlit GUI'yi baslat."""
    import subprocess
    import sys

    subprocess.run([sys.executable, "-m", "streamlit", "run", "streamlit_app.py"])


def main():
    """Ana fonksiyon."""
    parser = argparse.ArgumentParser(
        description="wmTTS - Ses Kaydi, Temizleme ve TTS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Komutlar")

    subparsers.add_parser("gui", help="Streamlit arayuzunu baslat")

    record_parser = subparsers.add_parser("record", help="Ses kaydi yap")
    record_parser.add_argument("-d", "--duration", type=int, default=30, help="Kayit suresi (saniye)")
    record_parser.add_argument("-o", "--output", default="recordings/voice.wav", help="Cikti dosyasi")

    process_parser = subparsers.add_parser("process", help="Ses dosyasini isle")
    process_parser.add_argument("-i", "--input", required=True, help="Giris dosyasi")
    process_parser.add_argument("-o", "--output", required=True, help="Cikti dosyasi")
    process_parser.add_argument("--no-breaths", action="store_true", help="Nefes seslerini kaldirma")

    analyze_parser = subparsers.add_parser("analyze", help="Ses dosyasini analiz et")
    analyze_parser.add_argument("-i", "--input", required=True, help="Giris dosyasi")

    tts_parser = subparsers.add_parser("tts", help="Metinden ses uret")
    tts_parser.add_argument("-t", "--text", required=True, help="Uretilecek metin")
    tts_parser.add_argument("-p", "--prompt", required=True, help="Referans ses dosyasi")
    tts_parser.add_argument("-o", "--output", default="output/result.wav", help="Cikti dosyasi")
    tts_parser.add_argument("-l", "--language", default="tr", help="Dil kodu (tr, en, de, vs.)")

    subparsers.add_parser("devices", help="Mevcut ses cihazlarini listele")

    args = parser.parse_args()

    if args.command == "gui":
        start_gui()
    elif args.command == "record":
        setup_directories()
        record_voice(args.duration, args.output)
    elif args.command == "process":
        setup_directories()
        process_audio(args.input, args.output, not args.no_breaths)
    elif args.command == "analyze":
        analyze_audio(args.input)
    elif args.command == "tts":
        setup_directories()
        generate_speech(args.text, args.prompt, args.output, args.language)
    elif args.command == "devices":
        list_audio_devices()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
