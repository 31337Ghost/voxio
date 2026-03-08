import io

import numpy as np
import soundfile as sf
from mlx_audio.tts.utils import load_model

from app.config import settings


class TTSBackendError(RuntimeError):
    pass


class QwenMlxTTSBackend:
    """Single-backend MVP: Qwen3-TTS via MLX-Audio (no fallback)."""

    def __init__(self) -> None:
        self._loaded = False
        self._model = None

    @property
    def loaded(self) -> bool:
        return self._loaded

    def load(self) -> None:
        if self._loaded:
            return
        try:
            self._model = load_model(settings.mlx_model_repo)
        except Exception as exc:  # noqa: BLE001 - propagate as backend error
            raise TTSBackendError(f"Failed to load MLX model '{settings.mlx_model_repo}': {exc}") from exc
        self._loaded = True

    def synthesize_wav(self, text: str, speed: float) -> bytes:
        if not self._loaded:
            self.load()

        try:
            results = list(
                self._model.generate(
                    text=text,
                    voice=settings.mlx_qwen_voice,
                    language=settings.mlx_language,
                    speed=speed,
                )
            )
        except Exception as exc:  # noqa: BLE001
            raise TTSBackendError(f"MLX synthesis failed: {exc}") from exc

        if not results:
            raise TTSBackendError("MLX synthesis returned no audio chunks")

        audio_obj = results[0]
        audio = getattr(audio_obj, "audio", None)
        if audio is None:
            raise TTSBackendError("MLX result has no audio payload")

        sample_rate = (
            getattr(audio_obj, "sample_rate", None)
            or getattr(audio_obj, "sampling_rate", None)
            or getattr(audio_obj, "sr", None)
            or 24000
        )

        audio_np = np.asarray(audio)
        if audio_np.size == 0:
            raise TTSBackendError("MLX synthesis produced empty audio")
        if audio_np.ndim > 1:
            audio_np = np.squeeze(audio_np)

        out = io.BytesIO()
        sf.write(out, audio_np, int(sample_rate), format="WAV", subtype="PCM_16")
        return out.getvalue()


backend = QwenMlxTTSBackend()
