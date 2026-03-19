"""
wmTTS Profesyonel Ses Temizleme Modulu
======================================
Ses klonlama icin optimize edilmis, endustri standartlarinda ses temizleme.

Kullanilan Teknikler:
- DeepFilterNet: Deep learning tabanli 48kHz gurultu temizleme
- Spectral Gating: Ek gurultu azaltma
- High-pass Filter: Dusuk frekans rumble temizleme
- De-essing: Sert 's' seslerini yumusatma
- Normalization: Tutarli ses seviyesi
- Silence Trimming: Bos bolgeleri kirpma

Referanslar:
- https://github.com/Rikorose/DeepFilterNet
- https://fish.audio/blog/ai-voice-cloning-complete-guide-2026/
"""

import numpy as np
import soundfile as sf
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
from scipy import signal
from scipy.io import wavfile
import warnings

warnings.filterwarnings("ignore")


class AudioProcessor:
    """
    Profesyonel ses temizleme sinifi.

    Ses klonlama icin optimize edilmis pipeline:
    1. Deep learning denoising (DeepFilterNet)
    2. High-pass filtering (rumble removal)
    3. De-essing (harsh sibilance reduction)
    4. Dynamic range compression
    5. Normalization
    6. Silence trimming
    """

    def __init__(self, sample_rate: int = 48000):
        """
        Args:
            sample_rate: Hedef ornekleme hizi (48000 onerilir)
        """
        self.sample_rate = sample_rate
        self._df_model = None
        self._df_state = None

    # ==================== YUKLE / KAYDET ====================

    def load_audio(self, file_path: str) -> Tuple[np.ndarray, int]:
        """
        Ses dosyasini yukle ve normalize et.

        - Mono'ya cevir
        - Hedef sample rate'e resample et
        - Float32 formatina cevir [-1, 1]
        """
        try:
            audio, sr = sf.read(file_path, dtype='float32')
        except Exception:
            sr, audio = wavfile.read(file_path)
            audio = audio.astype(np.float32) / 32768.0

        # Mono'ya cevir
        if audio.ndim > 1:
            audio = audio.mean(axis=1)

        # Resample
        if sr != self.sample_rate:
            audio = self._resample(audio, sr, self.sample_rate)

        return audio, self.sample_rate

    def save_audio(self, audio: np.ndarray, file_path: str) -> None:
        """Ses dosyasini 16-bit PCM WAV olarak kaydet."""
        # Clip to prevent overflow
        audio = np.clip(audio, -1.0, 1.0)
        audio_int = (audio * 32767).astype(np.int16)
        wavfile.write(file_path, self.sample_rate, audio_int)

    def _resample(self, audio: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
        """Ses dosyasini resample et."""
        if orig_sr == target_sr:
            return audio

        duration = len(audio) / orig_sr
        target_length = int(duration * target_sr)
        return signal.resample(audio, target_length)

    # ==================== DEEP LEARNING DENOISING ====================

    def _init_deepfilter(self):
        """DeepFilterNet modelini lazy-load et."""
        if self._df_model is None:
            try:
                from df.enhance import init_df
                self._df_model, self._df_state, _ = init_df()
            except ImportError:
                raise ImportError(
                    "DeepFilterNet yuklu degil. Kur: pip install deepfilternet"
                )

    def denoise_deep(self, audio: np.ndarray) -> np.ndarray:
        """
        DeepFilterNet ile derin ogrenme tabanli gurultu temizleme.

        Bu en etkili gurultu temizleme yontemidir.
        48kHz audio icin optimize edilmistir.
        """
        self._init_deepfilter()

        from df.enhance import enhance
        import torch

        # DeepFilterNet 48kHz bekler
        if self.sample_rate != 48000:
            audio_48k = self._resample(audio, self.sample_rate, 48000)
        else:
            audio_48k = audio

        # Tensor'a cevir
        audio_tensor = torch.from_numpy(audio_48k).unsqueeze(0).float()

        # Enhance
        enhanced = enhance(self._df_model, self._df_state, audio_tensor)
        enhanced = enhanced.squeeze().numpy()

        # Orijinal sample rate'e geri don
        if self.sample_rate != 48000:
            enhanced = self._resample(enhanced, 48000, self.sample_rate)

        return enhanced

    # ==================== KLASIK TEMIZLEME ====================

    def reduce_noise_spectral(
        self,
        audio: np.ndarray,
        noise_profile: Optional[np.ndarray] = None,
        prop_decrease: float = 0.8,
    ) -> np.ndarray:
        """
        Spectral gating ile gurultu azaltma.
        DeepFilterNet'e ek olarak kullanilabilir.
        """
        try:
            import noisereduce as nr

            if noise_profile is None:
                # Ilk 0.3 saniyeyi noise profile olarak kullan
                noise_len = min(int(self.sample_rate * 0.3), len(audio) // 4)
                noise_profile = audio[:noise_len]

            return nr.reduce_noise(
                y=audio,
                sr=self.sample_rate,
                y_noise=noise_profile,
                prop_decrease=prop_decrease,
                stationary=True,
            )
        except ImportError:
            warnings.warn("noisereduce yuklu degil, atlaniyor")
            return audio

    def apply_highpass_filter(
        self,
        audio: np.ndarray,
        cutoff_freq: float = 80
    ) -> np.ndarray:
        """
        High-pass filtre uygula.

        Dusuk frekanslari (rumble, AC hum) temizler.
        Ses klonlama icin 80Hz onerilir (300Hz cok agresif).
        """
        nyquist = self.sample_rate / 2
        normalized_cutoff = cutoff_freq / nyquist

        # Guvenlik kontrolu
        if normalized_cutoff >= 1:
            normalized_cutoff = 0.99

        b, a = signal.butter(4, normalized_cutoff, btype='high')
        return signal.filtfilt(b, a, audio)

    def apply_lowpass_filter(
        self,
        audio: np.ndarray,
        cutoff_freq: float = 16000
    ) -> np.ndarray:
        """
        Low-pass filtre uygula.

        Cok yuksek frekanslari (hiss, noise) temizler.
        """
        nyquist = self.sample_rate / 2
        normalized_cutoff = min(cutoff_freq / nyquist, 0.99)

        b, a = signal.butter(4, normalized_cutoff, btype='low')
        return signal.filtfilt(b, a, audio)

    def remove_dc_offset(self, audio: np.ndarray) -> np.ndarray:
        """DC offset'i kaldir."""
        return audio - np.mean(audio)

    # ==================== DE-ESSING ====================

    def apply_deessing(
        self,
        audio: np.ndarray,
        threshold: float = 0.3,
        frequency: float = 6000,
        reduction: float = 0.5,
    ) -> np.ndarray:
        """
        De-essing: Sert 's' ve 'sh' seslerini yumusat.

        Args:
            threshold: Tespit esigi (0-1)
            frequency: Hedef frekans (5000-8000 Hz tipik)
            reduction: Azaltma miktari (0-1)
        """
        # Sibilant bolgelerini tespit et
        nyquist = self.sample_rate / 2
        low = (frequency - 1000) / nyquist
        high = min((frequency + 2000) / nyquist, 0.99)

        b, a = signal.butter(2, [low, high], btype='band')
        sibilant = signal.filtfilt(b, a, audio)

        # Envelope follower
        envelope = np.abs(signal.hilbert(sibilant))

        # Smoothing
        window_size = int(self.sample_rate * 0.01)
        envelope = np.convolve(envelope, np.ones(window_size)/window_size, mode='same')

        # Threshold uygula
        max_env = np.max(envelope) + 1e-10
        mask = envelope / max_env > threshold

        # Reduction uygula
        gain = np.ones_like(audio)
        gain[mask] = 1.0 - reduction * (envelope[mask] / max_env)

        return audio * gain

    # ==================== DYNAMICS ====================

    def apply_compression(
        self,
        audio: np.ndarray,
        threshold_db: float = -20,
        ratio: float = 4.0,
        attack_ms: float = 5,
        release_ms: float = 50,
    ) -> np.ndarray:
        """
        Dinamik aralik sikistirma.

        Yuksek sesleri azaltir, daha tutarli seviye saglar.
        """
        # dB'ye cevir
        threshold = 10 ** (threshold_db / 20)

        # Envelope hesapla
        envelope = np.abs(audio)

        # Attack/Release smoothing
        attack_coef = np.exp(-1 / (self.sample_rate * attack_ms / 1000))
        release_coef = np.exp(-1 / (self.sample_rate * release_ms / 1000))

        smoothed = np.zeros_like(envelope)
        smoothed[0] = envelope[0]

        for i in range(1, len(envelope)):
            if envelope[i] > smoothed[i-1]:
                smoothed[i] = attack_coef * smoothed[i-1] + (1 - attack_coef) * envelope[i]
            else:
                smoothed[i] = release_coef * smoothed[i-1] + (1 - release_coef) * envelope[i]

        # Gain hesapla
        gain = np.ones_like(audio)
        above_threshold = smoothed > threshold

        if np.any(above_threshold):
            gain[above_threshold] = (
                threshold + (smoothed[above_threshold] - threshold) / ratio
            ) / (smoothed[above_threshold] + 1e-10)

        return audio * gain

    def normalize_audio(
        self,
        audio: np.ndarray,
        target_db: float = -3.0,
        method: str = "peak"
    ) -> np.ndarray:
        """
        Ses seviyesini normalize et.

        Args:
            target_db: Hedef seviye (peak icin -3dB, RMS icin -18dB onerilir)
            method: "peak" veya "rms"
        """
        if method == "peak":
            current_peak = np.max(np.abs(audio))
            if current_peak < 1e-10:
                return audio
            target_linear = 10 ** (target_db / 20)
            return audio * (target_linear / current_peak)

        elif method == "rms":
            current_rms = np.sqrt(np.mean(audio ** 2))
            if current_rms < 1e-10:
                return audio
            target_linear = 10 ** (target_db / 20)
            return audio * (target_linear / current_rms)

        return audio

    # ==================== SILENCE & TRIM ====================

    def trim_silence(
        self,
        audio: np.ndarray,
        threshold_db: float = -40,
        min_silence_ms: float = 100,
        padding_ms: float = 50,
    ) -> np.ndarray:
        """
        Bastaki ve sondaki sessizlikleri kirp.

        Args:
            threshold_db: Sessizlik esigi
            min_silence_ms: Minimum sessizlik suresi
            padding_ms: Kenarlardan birakilan bosluk
        """
        threshold = 10 ** (threshold_db / 20)

        # Envelope hesapla
        frame_length = int(self.sample_rate * 0.02)  # 20ms frames
        hop_length = frame_length // 2

        envelope = []
        for i in range(0, len(audio) - frame_length, hop_length):
            frame = audio[i:i + frame_length]
            envelope.append(np.sqrt(np.mean(frame ** 2)))

        envelope = np.array(envelope)

        # Sessiz olmayan frameleri bul
        non_silent = np.where(envelope > threshold)[0]

        if len(non_silent) == 0:
            return audio

        # Baslangic ve bitis indekslerini hesapla
        start_frame = max(0, non_silent[0] - int(padding_ms / 20))
        end_frame = min(len(envelope), non_silent[-1] + int(padding_ms / 20))

        start_sample = start_frame * hop_length
        end_sample = min(end_frame * hop_length + frame_length, len(audio))

        return audio[start_sample:end_sample]

    def remove_breaths(
        self,
        audio: np.ndarray,
        threshold: float = 0.02,
        min_breath_ms: float = 100,
        max_breath_ms: float = 800,
    ) -> np.ndarray:
        """
        Nefes seslerini tespit et ve azalt (tamamen kaldirma).

        Not: Tamamen kaldirmak yerine seviyesini dusurur,
        daha dogal sonuc verir.
        """
        frame_length = int(self.sample_rate * 0.02)
        hop_length = frame_length // 2

        # RMS envelope
        envelope = []
        for i in range(0, len(audio) - frame_length, hop_length):
            frame = audio[i:i + frame_length]
            envelope.append(np.sqrt(np.mean(frame ** 2)))

        envelope = np.array(envelope)

        # Nefes bolgelerini tespit et
        min_frames = int(min_breath_ms / 20)
        max_frames = int(max_breath_ms / 20)

        breath_regions = []
        in_breath = False
        start_idx = 0

        for i, e in enumerate(envelope):
            if e < threshold and not in_breath:
                in_breath = True
                start_idx = i
            elif e >= threshold and in_breath:
                in_breath = False
                duration = i - start_idx
                if min_frames <= duration <= max_frames:
                    breath_regions.append((start_idx, i))

        # Nefes bolgelerinin seviyesini dusur (tamamen kaldirma)
        result = audio.copy()
        for start, end in breath_regions:
            start_sample = start * hop_length
            end_sample = min(end * hop_length, len(audio))

            # Fade in/out ile yumusak gecis
            fade_len = min(int(self.sample_rate * 0.01), (end_sample - start_sample) // 4)

            # Seviyeyi %30'a dusur
            result[start_sample:end_sample] *= 0.3

            # Fade uygula
            if fade_len > 0:
                fade_in = np.linspace(1, 0.3, fade_len)
                fade_out = np.linspace(0.3, 1, fade_len)
                result[start_sample:start_sample + fade_len] = audio[start_sample:start_sample + fade_len] * fade_in
                result[end_sample - fade_len:end_sample] = audio[end_sample - fade_len:end_sample] * fade_out

        return result

    # ==================== ANALIZ ====================

    def analyze_quality(self, audio: np.ndarray) -> Dict[str, Any]:
        """
        Ses kalitesini analiz et.

        Returns:
            Dict with: duration, rms, peak, dynamic_range, estimated_snr, clipping
        """
        duration = len(audio) / self.sample_rate
        rms = float(np.sqrt(np.mean(audio ** 2)))
        peak = float(np.max(np.abs(audio)))

        # Dynamic range
        if rms > 0:
            dynamic_range = 20 * np.log10(peak / (rms + 1e-10))
        else:
            dynamic_range = 0

        # Clipping detection
        clipping_threshold = 0.99
        clipping_samples = np.sum(np.abs(audio) > clipping_threshold)
        clipping_percent = (clipping_samples / len(audio)) * 100

        # Estimated SNR (basit tahmin)
        noise_floor = np.percentile(np.abs(audio), 10)
        if noise_floor > 0:
            estimated_snr = 20 * np.log10(rms / (noise_floor + 1e-10))
        else:
            estimated_snr = 60  # Cok temiz

        return {
            "duration": duration,
            "sample_rate": self.sample_rate,
            "rms": rms,
            "rms_db": 20 * np.log10(rms + 1e-10),
            "peak": peak,
            "peak_db": 20 * np.log10(peak + 1e-10),
            "dynamic_range": dynamic_range,
            "estimated_snr": estimated_snr,
            "clipping_percent": clipping_percent,
            "quality_score": self._calculate_quality_score(estimated_snr, clipping_percent, dynamic_range),
        }

    def _calculate_quality_score(
        self,
        snr: float,
        clipping: float,
        dynamic_range: float
    ) -> str:
        """Kalite skoru hesapla."""
        score = 0

        # SNR (max 40 puan)
        if snr > 40:
            score += 40
        elif snr > 30:
            score += 30
        elif snr > 20:
            score += 20
        elif snr > 10:
            score += 10

        # Clipping (max 30 puan)
        if clipping < 0.01:
            score += 30
        elif clipping < 0.1:
            score += 20
        elif clipping < 1:
            score += 10

        # Dynamic range (max 30 puan)
        if 10 < dynamic_range < 25:
            score += 30
        elif 5 < dynamic_range < 30:
            score += 20
        elif dynamic_range > 0:
            score += 10

        if score >= 80:
            return "Mukemmel"
        elif score >= 60:
            return "Iyi"
        elif score >= 40:
            return "Orta"
        else:
            return "Dusuk"

    # ==================== PROFESYONEL PIPELINE ====================

    def process_for_voice_cloning(
        self,
        input_path: str,
        output_path: str,
        use_deep_denoise: bool = True,
        use_spectral_denoise: bool = False,
        highpass_freq: float = 80,
        apply_deessing: bool = True,
        apply_compression: bool = True,
        normalize_method: str = "peak",
        target_db: float = -3.0,
        trim_silence: bool = True,
        remove_breaths: bool = False,
    ) -> Dict[str, Any]:
        """
        Ses klonlama icin optimize edilmis tam pipeline.

        Onerilen ayarlar:
        - use_deep_denoise=True (en etkili)
        - highpass_freq=80 (rumble icin)
        - apply_deessing=True (sert s sesleri icin)
        - apply_compression=True (tutarli seviye icin)
        - normalize_method="peak", target_db=-3.0
        - trim_silence=True
        - remove_breaths=False (genelde gereksiz)

        Returns:
            Dict with processing info and quality metrics
        """
        # Yukle
        audio, sr = self.load_audio(input_path)
        original_duration = len(audio) / sr

        # DC offset kaldir
        audio = self.remove_dc_offset(audio)

        # 1. Deep Learning Denoising (en onemli adim)
        if use_deep_denoise:
            audio = self.denoise_deep(audio)

        # 2. Opsiyonel spectral denoising
        if use_spectral_denoise:
            audio = self.reduce_noise_spectral(audio)

        # 3. High-pass filter (rumble removal)
        if highpass_freq > 0:
            audio = self.apply_highpass_filter(audio, highpass_freq)

        # 4. De-essing
        if apply_deessing:
            audio = self.apply_deessing(audio)

        # 5. Nefes azaltma (opsiyonel)
        if remove_breaths:
            audio = self.remove_breaths(audio)

        # 6. Compression
        if apply_compression:
            audio = self.apply_compression(audio, threshold_db=-20, ratio=3.0)

        # 7. Silence trim
        if trim_silence:
            audio = self.trim_silence(audio)

        # 8. Final normalization
        audio = self.normalize_audio(audio, target_db, normalize_method)

        # Kaydet
        self.save_audio(audio, output_path)

        # Analiz
        quality = self.analyze_quality(audio)
        quality["original_duration"] = original_duration
        quality["processed_duration"] = len(audio) / sr
        quality["output_path"] = output_path

        return quality

    # Eski API uyumlulugu icin alias
    def process_full_pipeline(
        self,
        input_path: str,
        output_path: str,
        remove_breaths: bool = False,
        normalize: bool = True,
    ) -> Dict[str, Any]:
        """Eski API ile uyumluluk icin wrapper."""
        return self.process_for_voice_cloning(
            input_path=input_path,
            output_path=output_path,
            use_deep_denoise=True,
            remove_breaths=remove_breaths,
            apply_compression=normalize,
            normalize_method="peak" if normalize else None,
        )
