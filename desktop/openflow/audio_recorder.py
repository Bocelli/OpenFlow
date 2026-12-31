"""OpenFlow PC - Audio Recorder & VAD Filter
Cattura audio a bassa latenza con sounddevice e calcolo del livello RMS per la forma d'onda live.
Include filtro anti-silenzio e protezione contro le allucinazioni di Whisper.
"""

import io
import math
import wave
import numpy as np
import sounddevice as sd
from typing import Callable, List, Optional, Tuple


class AudioRecorder:
    def __init__(
        self,
        sample_rate: int = 16000,
        silence_threshold_rms: float = 0.012,
        min_speech_duration_s: float = 0.4,
        on_amplitude: Optional[Callable[[float], None]] = None
    ):
        self.sample_rate = sample_rate
        self.silence_threshold_rms = silence_threshold_rms
        self.min_speech_duration_s = min_speech_duration_s
        self.on_amplitude = on_amplitude

        self.stream: Optional[sd.InputStream] = None
        self.is_recording = False
        self.frames: List[np.ndarray] = []
        self.max_rms: float = 0.0
        self.device_index: Optional[int] = None

    @staticmethod
    def get_input_devices() -> List[Tuple[int, str, bool]]:
        """Restituisce l'elenco dei dispositivi di input audio disponibili: (indice, nome, is_default)."""
        devices = []
        default_in = sd.default.device[0]
        try:
            for idx, dev in enumerate(sd.query_devices()):
                if dev.get("max_input_channels", 0) > 0:
                    name = dev.get("name", f"Microfono {idx}")
                    hostapi = sd.query_hostapis()[dev.get("hostapi", 0)]["name"]
                    display_name = f"{name} ({hostapi})"
                    is_def = (idx == default_in)
                    devices.append((idx, display_name, is_def))
        except Exception as e:
            print(f"[AudioRecorder] Errore query dispositivi: {e}")
        return devices

    def set_device(self, device_index: Optional[int]) -> None:
        self.device_index = device_index

    def _audio_callback(self, indata: np.ndarray, frames: int, time_info, status) -> None:
        if not self.is_recording:
            return

        # indata è float32 normalizzato tra -1.0 e 1.0
        self.frames.append(indata.copy())

        # Calcolo energia RMS per VAD e feedback visivo
        rms = float(np.sqrt(np.mean(np.square(indata))))
        if rms > self.max_rms:
            self.max_rms = rms

        if self.on_amplitude:
            # Normalizzazione logaritmica ampiezza [0.0 - 1.0] per disegno forma d'onda fluido
            # Valori tipici voce: da 0.01 a 0.25
            clamped = min(max(rms * 4.5, 0.0), 1.0)
            self.on_amplitude(clamped)

    def start_recording(self) -> bool:
        if self.is_recording:
            return True

        self.frames = []
        self.max_rms = 0.0
        self.is_recording = True

        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32",
                device=self.device_index,
                callback=self._audio_callback,
                blocksize=int(self.sample_rate * 0.05)  # Frame da 50ms per massima reattività
            )
            self.stream.start()
            return True
        except Exception as e:
            print(f"[AudioRecorder] Impossibile avviare registrazione microfono: {e}")
            self.is_recording = False
            self.stream = None
            return False

    def stop_recording(self) -> Tuple[Optional[bytes], str]:
        """
        Interrompe la registrazione e valida l'audio catturato.
        Restituisce (wav_bytes, status_message).
        Se il parlato è silenzio o troppo breve, restituisce (None, motivo).
        """
        if not self.is_recording:
            return None, "Non in registrazione"

        self.is_recording = False
        if self.stream is not None:
            try:
                self.stream.stop()
                self.stream.close()
            except Exception:
                pass
            self.stream = None

        if not self.frames:
            return None, "Nessun dato audio catturato"

        # Concatenazione blocchi float32
        audio_data = np.concatenate(self.frames, axis=0)
        total_samples = len(audio_data)
        duration_s = total_samples / self.sample_rate

        # 1. Filtro durata minima (anti click accidentale)
        if duration_s < self.min_speech_duration_s:
            return None, f"Audio troppo breve ({duration_s:.2f}s)"

        # 2. Filtro VAD anti-silenzio (previene allucinazioni su Groq/Whisper)
        if self.max_rms < self.silence_threshold_rms:
            return None, f"Silenzio rilevato (RMS massimo: {self.max_rms:.4f})"

        # 3. Conversione in PCM 16-bit
        int16_data = (np.clip(audio_data, -1.0, 1.0) * 32767).astype(np.int16)

        # 4. Codifica WAV in memoria (BytesIO - zero overhead disco)
        wav_buffer = io.BytesIO()
        with wave.open(wav_buffer, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)  # 16 bit = 2 bytes
            wf.setframerate(self.sample_rate)
            wf.writeframes(int16_data.tobytes())

        wav_bytes = wav_buffer.getvalue()
        return wav_bytes, f"Audio registrato ({duration_s:.1f}s, {len(wav_bytes) // 1024} KB)"
