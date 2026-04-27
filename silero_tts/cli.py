import argparse
import sys

from .engine import DEFAULT_LANGUAGE, DEFAULT_MODEL_ID, DEFAULT_REPO, DEFAULT_SAMPLE_RATE, DEFAULT_SPEAKER, SileroTTSEngine


def _read_text(args: argparse.Namespace) -> str:
    if args.text:
        return args.text
    if args.phrase:
        return " ".join(args.phrase)
    return sys.stdin.read().strip()


def main() -> int:
    parser = argparse.ArgumentParser(description="Silero TTS CLI")
    parser.add_argument("phrase", nargs="*", help="Text to synthesize. If omitted, stdin is read.")
    parser.add_argument("--text", help="Text to synthesize. Overrides positional text.")
    parser.add_argument("--out", default="silero.wav", help="Output WAV path")
    parser.add_argument("--language", default=DEFAULT_LANGUAGE, help="Silero language code")
    parser.add_argument("--model-id", default=DEFAULT_MODEL_ID, help="Silero torch.hub model id")
    parser.add_argument("--speaker", default=DEFAULT_SPEAKER, help="Voice name inside the selected model")
    parser.add_argument("--sample-rate", type=int, default=DEFAULT_SAMPLE_RATE)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--repo", default=DEFAULT_REPO, help="torch.hub repository or local repo path")
    parser.add_argument("--no-accent", action="store_true", help="Disable Russian accent placement")
    parser.add_argument("--no-yo", action="store_true", help="Disable Russian ё handling")
    parser.add_argument("--list-models", action="store_true", help="Print available Silero TTS models and exit")
    parser.add_argument("--refresh-model-list", action="store_true", help="Refresh torch.hub repository metadata")
    args = parser.parse_args()

    if args.list_models:
        models = SileroTTSEngine.list_models(repo=args.repo, force_reload=args.refresh_model_list)
        print("language\tmodel_id\tsample_rates\tspeakers")
        for model in models:
            print(model.format_row())
        return 0

    text = _read_text(args)
    if not text:
        parser.error("No input text provided")

    engine = SileroTTSEngine(
        language=args.language,
        model_id=args.model_id,
        device=args.device,
        repo=args.repo,
    )
    out = engine.synthesize_to_file(
        text=text,
        out_path=args.out,
        speaker=args.speaker,
        sample_rate=args.sample_rate,
        put_accent=not args.no_accent,
        put_yo=not args.no_yo,
    )
    print(f"WAV saved to {out}")
    return 0
