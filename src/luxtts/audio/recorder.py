"""LuxTTS Audio Recorder Module.

Mikrofondan ses kaydı modülü.
"""

import sounddevice as sd
import numpy as np
from pathlib import Path
from typing import Optional, Callable
import threading
import time


class AudioRecorder:
    """Mikrofondan ses kaydı sınıfı."""

    def __init__(self, sample_rate: int = 48000, channels: int = 1):
        self.sample_rate = sample_rate
        self.channels = channels
        self.recording = False
        self.audio_data: list[np.ndarray] = []
        self.stream: Optional[sd.InputStream] = None

    def start_recording(self, callback: Optional[Callable] = None) -> None:
        """Kaydı başlat."""
        self.audio_data = []
        self.recording = True

        def audio_callback(indata, frames, time_info, status):
            if status:
                print(f"Status: {status}")
            self.audio_data.append(indata.copy())
            if callback is not None:
                callback(indata)

        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            callback=audio_callback,
        )
        self.stream.start()

    def stop_recording(self) -> np.ndarray:
        """Kaydı durdur ve birleştir."""
        self.recording = False
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None

        if not self.audio_data:
            return np.array([])

        return np.concatenate(self.audio_data, axis=0).flatten()

    def record_duration(self, duration: float, output_path: Optional[str] = None) -> np.ndarray:
        """Belirli süre kaydet."""
        recording = sd.rec(
            int(duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="float32",
        )
        sd.wait()

        if output_path:
            import soundfile as sf

            sf.write(output_path, recording, self.sample_rate)

        return recording.flatten()

    def get_input_devices(self) -> list[dict]:
        """Mevcut giriş cihazlarını listele."""
        return sd.query_devices(kind="input")

    def set_input_device(self, device_index: int) -> None:
        """Giriş cihazını ayarla."""
        sd.default.device["input"] = device_index


def list_audio_devices() -> None:
    """Tüm ses cihazlarını listele."""
    print("\n=== Ses Cihazları ===")
    devices = sd.query_devices()
    for i, device in enumerate(devices):
        print(f"{i}: {device}")
    print()


if __name__ == "__main__":
    list_audio_devices()
