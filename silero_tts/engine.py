from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional


DEFAULT_LANGUAGE = "ru"
DEFAULT_MODEL_ID = "v4_ru"
DEFAULT_REPO = "snakers4/silero-models"
DEFAULT_SPEAKER = "baya"
DEFAULT_SAMPLE_RATE = 48000


@dataclass(frozen=True)
class SileroTTSModelInfo:
    language: str
    model_id: str
    sample_rates: tuple[int, ...] = ()
    speakers: tuple[str, ...] = ()
    example: str = ""

    def format_row(self) -> str:
        sample_rates = ", ".join(str(rate) for rate in self.sample_rates) or "-"
        speakers = ", ".join(self.speakers) or "-"
        return f"{self.language}\t{self.model_id}\t{sample_rates}\t{speakers}"


class SileroTTSEngine:
    """Thin API wrapper around Silero TTS with automatic torch.hub download."""

    def __init__(
        self,
        language: str = DEFAULT_LANGUAGE,
        model_id: str = DEFAULT_MODEL_ID,
        device: Optional[str] = None,
        repo: str = DEFAULT_REPO,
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

    @staticmethod
    def list_models(
        repo: str = DEFAULT_REPO,
        *,
        force_reload: bool = False,
        skip_validation: bool = False,
    ) -> list[SileroTTSModelInfo]:
        repo_dir = _resolve_silero_repo_dir(
            repo,
            force_reload=force_reload,
            skip_validation=skip_validation,
        )
        models_file = repo_dir / "models.yml"
        if not models_file.exists():
            raise RuntimeError(f"Silero models.yml was not found in {repo_dir}")

        try:
            import yaml
        except ImportError as exc:
            raise RuntimeError("PyYAML is required to list Silero models") from exc

        with models_file.open("r", encoding="utf-8") as yaml_file:
            models = yaml.safe_load(yaml_file) or {}

        tts_models = models.get("tts_models")
        if not isinstance(tts_models, dict):
            raise RuntimeError(f"Silero models.yml has no tts_models section: {models_file}")

        result: list[SileroTTSModelInfo] = []
        for language, language_models in sorted(tts_models.items()):
            if not isinstance(language_models, dict):
                continue
            for model_id, model_versions in sorted(language_models.items()):
                latest = _latest_model_config(model_versions)
                result.append(
                    SileroTTSModelInfo(
                        language=str(language),
                        model_id=str(model_id),
                        sample_rates=_tuple_of_ints(latest.get("sample_rate")),
                        speakers=_tuple_of_strings(latest.get("speakers")),
                        example=str(latest.get("example") or ""),
                    )
                )
        return result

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


def _resolve_silero_repo_dir(
    repo: str,
    *,
    force_reload: bool = False,
    skip_validation: bool = False,
) -> Path:
    local_repo = Path(repo).expanduser()
    if local_repo.exists():
        return local_repo.resolve()

    import torch

    get_cache_or_reload = getattr(torch.hub, "_get_cache_or_reload", None)
    if get_cache_or_reload is None:
        raise RuntimeError("installed torch.hub does not expose repository metadata access")
    return Path(
        get_cache_or_reload(
            repo,
            force_reload,
            True if repo == DEFAULT_REPO else None,
            "load",
            verbose=False,
            skip_validation=skip_validation,
        )
    )


def _latest_model_config(model_versions) -> dict:
    if not isinstance(model_versions, dict):
        return {}
    latest = model_versions.get("latest")
    if isinstance(latest, dict):
        return latest
    return model_versions


def _tuple_of_ints(value) -> tuple[int, ...]:
    if isinstance(value, (list, tuple)):
        return tuple(int(item) for item in value)
    if isinstance(value, int):
        return (value,)
    return ()


def _tuple_of_strings(value) -> tuple[str, ...]:
    if isinstance(value, dict):
        return tuple(str(item) for item in value.keys())
    if isinstance(value, (list, tuple)):
        return tuple(str(item) for item in value)
    if isinstance(value, str):
        return (value,)
    return ()
