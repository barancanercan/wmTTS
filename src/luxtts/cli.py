"""LuxTTS CLI - Komut Satırı Arayüzü.

Ses kaydı, temizleme ve TTS klonlama için CLI.
"""

import argparse
import os
import sys
from pathlib import Path
from luxtts.audio import AudioProcessor, AudioRecorder, list_audio_devices
from luxtts.tts import LuxTTSEngine


def setup_directories():
    """Gerekli dizinleri oluştur."""
    dirs = ["temp", "processed", "output"]
    for d in dirs:
        Path(d).mkdir(exist_ok=True)


def record_voice(duration: int, output: str):
    """Ses kaydı yap."""
    print(f"\n🎙️ {duration} saniye kayıt başlıyor...")
    print("Konuşmaya hazır ol!")

    recorder = AudioRecorder()
    audio = recorder.record_duration(duration, output)

    print(f"✅ Kayıt tamamlandı: {output}")
    return output


def process_audio(input_file: str, output_file: str, remove_breaths: bool = True):
    """Ses dosyasını işle."""
    print(f"\n🔧 Ses işleniyor: {input_file}")

    processor = AudioProcessor()
    result = processor.process_full_pipeline(
        input_file,
        output_file,
        remove_breaths=remove_breaths,
    )

    print(f"✅ İşlem tamamlandı: {output_file}")
    print(f"   Orijinal süre: {result['original_duration']:.2f}s")
    print(f"   İşlenmiş süre: {result['processed_duration']:.2f}s")
    print(f"   RMS: {result['rms']:.4f}")
    print(f"   Peak: {result['peak']:.4f}")


def analyze_audio(input_file: str):
    """Ses dosyasını analiz et."""
    processor = AudioProcessor()
    audio, sr = processor.load_audio(input_file)
    quality = processor.analyze_quality(audio)

    print(f"\n📊 Ses Analizi: {input_file}")
    print(f"   Süre: {quality['duration']:.2f}s")
    print(f"   Örnekleme hızı: {quality['sample_rate']}Hz")
    print(f"   RMS: {quality['rms']:.4f}")
    print(f"   Peak: {quality['peak']:.4f}")
    print(f"   Dinamik aralık: {quality['dynamic_range']:.2f}dB")


def generate_speech(
    text: str,
    prompt_audio: str,
    output: str,
    device: str = "cuda",
):
    """Metinden ses üret."""
    print(f"\n🔊 Ses üretiliyor...")
    print(f"   Referans: {prompt_audio}")
    print(f"   Metin: {text[:50]}...")

    engine = LuxTTSEngine(device=device)
    engine.text_to_speech(text, prompt_audio, output)

    print(f"✅ Ses üretildi: {output}")


def start_gui():
    """GUI'yi başlat."""
    from luxtts.gui.app import main as gui_main

    gui_main()


def main():
    """Ana fonksiyon."""
    parser = argparse.ArgumentParser(
        description="LuxTTS - Ses Kaydı, Temizleme ve TTS",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Komutlar")

    gui_parser = subparsers.add_parser("gui", help="Grafik arayüzünü başlat")

    record_parser = subparsers.add_parser("record", help="Ses kaydı yap")
    record_parser.add_argument("-d", "--duration", type=int, default=30, help="Kayıt süresi (saniye)")
    record_parser.add_argument("-o", "--output", default="recordings/voice.wav", help="Çıktı dosyası")

    process_parser = subparsers.add_parser("process", help="Ses dosyasını işle")
    process_parser.add_argument("-i", "--input", required=True, help="Giriş dosyası")
    process_parser.add_argument("-o", "--output", required=True, help="Çıktı dosyası")
    process_parser.add_argument("--no-breaths", action="store_true", help="Nefes seslerini kaldırma")

    analyze_parser = subparsers.add_parser("analyze", help="Ses dosyasını analiz et")
    analyze_parser.add_argument("-i", "--input", required=True, help="Giriş dosyası")

    tts_parser = subparsers.add_parser("tts", help="Metinden ses üret")
    tts_parser.add_argument("-t", "--text", required=True, help="Üretilecek metin")
    tts_parser.add_argument("-p", "--prompt", required=True, help="Referans ses dosyası")
    tts_parser.add_argument("-o", "--output", default="output/result.wav", help="Çıktı dosyası")
    tts_parser.add_argument("-d", "--device", default="cuda", choices=["cuda", "cpu"], help="Cihaz")

    devices_parser = subparsers.add_parser("devices", help="Mevcut ses cihazlarını listele")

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
        generate_speech(args.text, args.prompt, args.output, args.device)
    elif args.command == "devices":
        list_audio_devices()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
