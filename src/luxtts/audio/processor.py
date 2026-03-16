"""LuxTTS Audio Processing Module.

Ses temizleme, filtreleme ve ön işleme modülü.
"""

import numpy as np
import soundfile as sf
from pathlib import Path
from typing import Optional, Union
import noisereduce as nr
from scipy import signal
from scipy.io import wavfile
import librosa


class AudioProcessor:
    """Ses işleme sınıfı - gürültü temizleme, filtreleme, normalizasyon."""

    def __init__(self, sample_rate: int = 48000, segment_length: float = 10.0):
        self.sample_rate = sample_rate
        self.segment_length = segment_length

    def load_audio(self, file_path: str) -> tuple[np.ndarray, int]:
        """Ses dosyasını yükle."""
        try:
            sr, audio = wavfile.read(file_path)
            audio = audio.astype(np.float32) / 32768.0
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            if sr != self.sample_rate:
                num_samples = int(len(audio) * self.sample_rate / sr)
                audio = signal.resample(audio, num_samples)
                sr = self.sample_rate
            return audio, int(sr)
        except Exception:
            audio, sr = sf.read(file_path, dtype="float32")
            if audio.ndim > 1:
                audio = audio.mean(axis=1)
            if sr != self.sample_rate:
                audio = librosa.resample(audio, orig_sr=sr, target_sr=self.sample_rate)
                sr = self.sample_rate
            return audio, int(sr)

    def save_audio(self, audio: np.ndarray, file_path: str) -> None:
        """Ses dosyasını kaydet."""
        audio_int = (audio * 32767).astype(np.int16)
        wavfile.write(file_path, self.sample_rate, audio_int)

    def reduce_noise(
        self,
        audio: np.ndarray,
        noise_profile: Optional[np.ndarray] = None,
        stationary: bool = True,
        n_std_thresh_stationary: float = 1.5,
        prop_decrease: float = 1.0,
    ) -> np.ndarray:
        """Gürültü azaltma."""
        if stationary and noise_profile is not None:
            reduced = nr.reduce_noise(
                y=audio,
                sr=self.sample_rate,
                y_noise=noise_profile,
                n_std_thresh_stationary=n_std_thresh_stationary,
                prop_decrease=prop_decrease,
            )
        else:
            reduced = nr.reduce_noise(
                y=audio,
                sr=self.sample_rate,
                stationary=stationary,
                n_std_thresh_stationary=n_std_thresh_stationary,
                prop_decrease=prop_decrease,
            )
        return reduced

    def apply_highpass_filter(self, audio: np.ndarray, cutoff_freq: float = 300) -> np.ndarray:
        """High-pass filtre uygula (300Hz altındaki frekansları keser)."""
        nyquist = self.sample_rate / 2
        normalized_cutoff = cutoff_freq / nyquist
        b, a = signal.butter(4, normalized_cutoff, btype="high")
        filtered = signal.filtfilt(b, a, audio)
        return filtered

    def remove_dc_offset(self, audio: np.ndarray) -> np.ndarray:
        """DC offset'i kaldır."""
        return audio - np.mean(audio)

    def normalize_audio(self, audio: np.ndarray, target_db: float = -3.0) -> np.ndarray:
        """Ses seviyesini normalize et."""
        current_db = 20 * np.log10(np.sqrt(np.mean(audio**2)))
        gain_db = target_db - current_db
        gain = 10 ** (gain_db / 20)
        return audio * gain

    def trim_silence(
        self,
        audio: np.ndarray,
        silence_thresh: float = 0.01,
        min_silence_duration: float = 0.5,
    ) -> np.ndarray:
        """Baştaki ve sondaki sessizlikleri kırp."""
        energy = np.abs(audio)
        threshold = silence_thresh * np.max(energy)

        non_silent = np.where(energy > threshold)[0]

        if len(non_silent) == 0:
            return audio

        start_idx = non_silent[0]
        end_idx = non_silent[-1]

        return audio[start_idx:end_idx]

    def detect_and_remove_breaths(self, audio: np.ndarray, threshold: float = 0.02) -> np.ndarray:
        """Nefes seslerini tespit et ve kaldır."""
        energy = np.abs(librosa.feature.rms(y=audio, frame_length=2048, hop_length=512))
        energy = energy.flatten()

        breath_regions = []
        in_breath = False
        start_idx = 0

        for i, e in enumerate(energy):
            if e < threshold and not in_breath:
                in_breath = True
                start_idx = i
            elif e >= threshold and in_breath:
                in_breath = False
                if i - start_idx > 5:
                    breath_regions.append((start_idx, i))

        mask = np.ones(len(audio), dtype=bool)
        for start, end in breath_regions:
            start_sample = start * 512
            end_sample = end * 512
            mask[start_sample:end_sample] = False

        return audio[mask]

    def split_audio(self, audio: np.ndarray, segment_length: float = 10.0, overlap: float = 0.5) -> list[np.ndarray]:
        """Uzun ses dosyalarını parçalara böl."""
        segment_samples = int(self.segment_length * self.sample_rate)
        hop_samples = int(segment_samples * (1 - overlap))

        segments = []
        for i in range(0, len(audio) - segment_samples, hop_samples):
            segments.append(audio[i : i + segment_samples])

        if len(audio) % segment_samples != 0:
            segments.append(audio[-segment_samples:])

        return segments

    def calculate_snr(self, audio: np.ndarray, noise_profile: np.ndarray) -> float:
        """Signal-to-Noise Ratio hesapla."""
        signal_power = np.mean(audio**2)
        noise_power = np.mean(noise_profile**2)
        if noise_power == 0:
            return float("inf")
        snr = 10 * np.log10(signal_power / noise_power)
        return snr

    def analyze_quality(self, audio: np.ndarray) -> dict:
        """Ses kalitesini analiz et."""
        return {
            "duration": len(audio) / self.sample_rate,
            "sample_rate": self.sample_rate,
            "rms": float(np.sqrt(np.mean(audio**2))),
            "peak": float(np.max(np.abs(audio))),
            "dynamic_range": float(20 * np.log10(np.max(np.abs(audio)) / (np.sqrt(np.mean(audio**2)) + 1e-10))),
        }

    def process_full_pipeline(
        self,
        input_path: str,
        output_path: str,
        remove_breaths: bool = True,
        normalize: bool = True,
    ) -> dict:
        """Tam işlem pipeline'ı."""
        audio, sr = self.load_audio(input_path)
        original_duration = len(audio) / sr

        noise_profile = audio[: int(sr * 0.5)]
        audio = self.remove_dc_offset(audio)
        audio = self.reduce_noise(audio, noise_profile)
        audio = self.apply_highpass_filter(audio, cutoff_freq=300)

        if remove_breaths:
            audio = self.detect_and_remove_breaths(audio)

        audio = self.trim_silence(audio)

        if normalize:
            audio = self.normalize_audio(audio, target_db=-3.0)

        self.save_audio(audio, output_path)

        quality = self.analyze_quality(audio)
        quality["original_duration"] = original_duration
        quality["processed_duration"] = len(audio) / sr

        return quality
