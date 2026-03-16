"""LuxTTS TTS Module.

LuxTTS modeli ile ses klonlama modülü.
"""

import torch
import soundfile as sf
from pathlib import Path
from typing import Optional
import numpy as np


class LuxTTSEngine:
    """LuxTTS ses klonlama motoru."""

    def __init__(self, device: str = "cuda"):
        self.device = device
        self.model = None
        self.initialized = False

    def initialize(self) -> None:
        """Modeli yükle."""
        if self.initialized:
            return

        if self.device == "cuda" and not torch.cuda.is_available():
            print("CUDA not available, switching to CPU")
            self.device = "cpu"

        from zipvoice.luxvoice import LuxTTS

        print(f"Loading LuxTTS model on {self.device}...")
        self.model = LuxTTS(device=self.device)
        self.initialized = True
        print("LuxTTS model loaded successfully!")

    def encode_prompt(
        self,
        audio_path: str,
        duration: float = 5.0,
        rms: float = 0.01,
    ) -> dict:
        """Referans ses dosyasını encode et."""
        if not self.initialized:
            self.initialize()

        prompt_audio, sr = sf.read(audio_path)
        if prompt_audio.ndim > 1:
            prompt_audio = prompt_audio.mean(axis=1)

        encode_dict = self.model.encode_prompt(prompt_audio, duration=duration, rms=rms)
        return encode_dict

    def generate(
        self,
        text: str,
        encode_dict: dict,
        num_steps: int = 4,
        t_shift: float = 0.9,
        speed: float = 1.0,
        return_smooth: bool = False,
    ) -> np.ndarray:
        """Metinden ses üret."""
        if not self.initialized:
            self.initialize()

        final_wav = self.model.generate_speech(
            text,
            encode_dict,
            num_steps=num_steps,
            t_shift=t_shift,
            speed=speed,
            return_smooth=return_smooth,
        )

        return final_wav.numpy().squeeze()

    def text_to_speech(
        self,
        text: str,
        prompt_audio_path: str,
        output_path: str,
        duration: float = 5.0,
        rms: float = 0.01,
        num_steps: int = 4,
        t_shift: float = 0.9,
        speed: float = 1.0,
        return_smooth: bool = False,
    ) -> str:
        """Metni sese dönüştür ve kaydet."""
        encode_dict = self.encode_prompt(prompt_audio_path, duration=duration, rms=rms)
        audio = self.generate(
            text,
            encode_dict,
            num_steps=num_steps,
            t_shift=t_shift,
            speed=speed,
            return_smooth=return_smooth,
        )

        sf.write(output_path, audio, 48000)
        return output_path

    def get_available_devices(self) -> list[str]:
        """Mevcut cihazları döndür."""
        devices = []
        if torch.cuda.is_available():
            devices.append("cuda")
        if torch.backends.mps.is_available():
            devices.append("mps")
        devices.append("cpu")
        return devices
