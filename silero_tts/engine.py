from __future__ import annotations

from pathlib import Path
from typing import Optional


DEFAULT_LANGUAGE = "ru"
DEFAULT_MODEL_ID = "v4_ru"
DEFAULT_SPEAKER = "baya"
DEFAULT_SAMPLE_RATE = 48000


class SileroTTSEngine:
    """Thin API wrapper around Silero TTS with automatic torch.hub download."""

    def __init__(
        self,
        language: str = DEFAULT_LANGUAGE,
        model_id: str = DEFAULT_MODEL_ID,
        device: Optional[str] = None,
        repo: str = "snakers4/silero-models",
    ):
        import torch

        self.language = language
        self.model_id = model_id
        self.device = self._resolve_device(device)
        self.repo = repo

        self.model, self.example_text = torch.hub.load(
            repo_or_dir=repo,
            model="silero_tts",
            language=language,
            speaker=model_id,
        )
        self.model.to(self.device)

    @staticmethod
    def _resolve_device(device: Optional[str]) -> str:
        if not device or device == "auto":
            import torch

            return "cuda" if torch.cuda.is_available() else "cpu"
        return device

    def synthesize(
        self,
        text: str,
        speaker: str = DEFAULT_SPEAKER,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
        put_accent: bool = True,
        put_yo: bool = True,
    ):
        import numpy as np

        audio = self.model.apply_tts(
            text=text,
            speaker=speaker,
            sample_rate=sample_rate,
            put_accent=put_accent,
            put_yo=put_yo,
        )
        if hasattr(audio, "detach"):
            audio = audio.detach().cpu().numpy()
        return np.asarray(audio, dtype=np.float32)

    def synthesize_to_file(
        self,
        text: str,
        out_path: str | Path,
        speaker: str = DEFAULT_SPEAKER,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
        put_accent: bool = True,
        put_yo: bool = True,
    ) -> Path:
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        import soundfile as sf

        audio = self.synthesize(
            text=text,
            speaker=speaker,
            sample_rate=sample_rate,
            put_accent=put_accent,
            put_yo=put_yo,
        )
        sf.write(out, audio, sample_rate)
        return out
