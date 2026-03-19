"""
wmTTS TTS Module - XTTS Engine
==============================
Supports:
- XTTS v2 Docker (Turkish + 16 languages)
- XTTS HuggingFace Spaces API (Cloud deployment)
"""

import requests
import shutil
from pathlib import Path
from typing import Optional


class XTTSEngine:
    """
    XTTS v2 Engine - Docker tabanli, Turkce destekli ses klonlama.

    Desteklenen diller:
    en, es, fr, de, it, pt, pl, tr, ru, nl, cs, ar, zh-cn, ja, hu, ko, hi
    """

    def __init__(self, api_url: str = "http://localhost:5002", use_hf_api: bool = False):
        """
        XTTS Engine baslat.

        Args:
            api_url: Docker API URL'i
            use_hf_api: True ise HuggingFace Spaces API kullan
        """
        self.api_url = api_url
        self.use_hf_api = use_hf_api
        self._hf_client = None

    def is_available(self) -> bool:
        """Servis calisiyor mu kontrol et."""
        # Oncelik: Docker
        if self._check_docker():
            return True

        # Alternatif: HuggingFace API
        if self.use_hf_api or not self._check_docker():
            return self._check_hf_api()

        return False

    def _check_docker(self) -> bool:
        """Docker servisi calisiyor mu kontrol et."""
        try:
            response = requests.get(f"{self.api_url}/health", timeout=5)
            return response.status_code == 200
        except Exception:
            return False

    def _check_hf_api(self) -> bool:
        """HuggingFace Spaces API kullanilabilir mi kontrol et."""
        try:
            from gradio_client import Client
            return True
        except ImportError:
            return False

    def _get_hf_client(self):
        """HuggingFace Gradio client al (lazy loading)."""
        if self._hf_client is None:
            try:
                from gradio_client import Client
                self._hf_client = Client("coqui/xtts")
            except Exception as e:
                raise RuntimeError(f"HuggingFace client olusturulamadi: {e}")
        return self._hf_client

    def text_to_speech(
        self,
        text: str,
        speaker_wav_path: str,
        output_path: str,
        language: str = "tr",
        speed: float = 1.0,
    ) -> str:
        """
        Metni sese donustur (ses klonlama ile).

        Args:
            text: Okunacak metin
            speaker_wav_path: Referans ses dosyasi (klonlanacak ses)
            output_path: Cikti dosya yolu
            language: Dil kodu (tr, en, de, fr, vs.)
            speed: Konusma hizi (0.5 - 2.0)

        Returns:
            Cikti dosya yolu
        """
        # Docker varsa onu kullan
        if self._check_docker():
            return self._tts_docker(text, speaker_wav_path, output_path, language, speed)

        # Yoksa HuggingFace API
        if self._check_hf_api():
            return self._tts_huggingface(text, speaker_wav_path, output_path, language, speed)

        raise RuntimeError(
            "XTTS servisi bulunamadi!\n"
            "Secenekler:\n"
            "1. Docker: docker-compose up -d\n"
            "2. HuggingFace: pip install gradio_client"
        )

    def _tts_docker(
        self,
        text: str,
        speaker_wav_path: str,
        output_path: str,
        language: str,
        speed: float,
    ) -> str:
        """Docker API ile TTS."""
        with open(speaker_wav_path, "rb") as f:
            files = {"speaker_wav": f}
            data = {
                "text": text,
                "language": language,
                "speed": speed,
            }

            response = requests.post(
                f"{self.api_url}/tts",
                files=files,
                data=data,
                timeout=600,  # 10 dakika - CPU'da uzun metinler icin
            )

        if response.status_code != 200:
            error = response.json().get("error", "Unknown error")
            raise RuntimeError(f"TTS hatasi: {error}")

        # Ses dosyasini kaydet
        with open(output_path, "wb") as f:
            f.write(response.content)

        return output_path

    def _tts_huggingface(
        self,
        text: str,
        speaker_wav_path: str,
        output_path: str,
        language: str,
        speed: float,
    ) -> str:
        """HuggingFace Spaces API ile TTS."""
        try:
            from gradio_client import handle_file

            client = self._get_hf_client()

            result = client.predict(
                prompt=text,
                language=language,
                audio_file_pth=handle_file(speaker_wav_path),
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
            shutil.copy(result_audio, output_path)

            return output_path

        except Exception as e:
            raise RuntimeError(f"HuggingFace API hatasi: {e}")


def get_engine() -> XTTSEngine:
    """
    XTTS engine'i dondur.

    Returns:
        XTTSEngine instance
    """
    engine = XTTSEngine()
    if engine.is_available():
        return engine
    else:
        raise RuntimeError(
            "XTTS servisi bulunamadi!\n"
            "Secenekler:\n"
            "1. Docker: docker-compose up -d\n"
            "2. HuggingFace: pip install gradio_client"
        )
