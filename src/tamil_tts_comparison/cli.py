from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .audio import audio_stats, is_silent
from .config import (
    AUDIO_DIR,
    ENGINES,
    ENGINE_BY_ID,
    ROOT,
    Engine,
    Voice,
    output_path,
)
from .engines import get_engine_module
from .metadata import build_entry, load_metadata, upsert_entry
from .prompts import load_prompts
from .report import write_report_files


def _select_engines(engine_arg: str) -> list[Engine]:
    if engine_arg == "all":
        return list(ENGINES)
    if engine_arg not in ENGINE_BY_ID:
        choices = ", ".join(["all", *ENGINE_BY_ID])
        raise SystemExit(f"Unknown engine '{engine_arg}'. Choose from: {choices}")
    return [ENGINE_BY_ID[engine_arg]]


BASE_ENTRY_KEYS = {
    "engine",
    "engine_name",
    "model",
    "provider",
    "voice_id",
    "voice",
    "gender",
    "prompt_id",
    "text",
    "file",
    "duration_sec",
    "sample_rate",
    "channels",
    "peak_dbfs",
    "rms_dbfs",
    "bytes",
    "generated_at",
}


def _existing_entries() -> dict[tuple[str, str, str], dict]:
    return {
        (e.get("engine"), e.get("voice_id"), e.get("prompt_id")): e
        for e in load_metadata().get("entries", [])
    }


def cmd_generate(args: argparse.Namespace) -> int:
    engines = _select_engines(args.engine)
    prompts = load_prompts()
    if args.prompt:
        prompts = [p for p in prompts if p.id == args.prompt]
        if not prompts:
            raise SystemExit(f"Unknown prompt: {args.prompt}")
    failures: list[str] = []
    generated = 0
    existing = _existing_entries()

    for engine in engines:
        voices = list(engine.voices)
        if args.voice:
            voices = [v for v in voices if v.id == args.voice]
            if not voices:
                raise SystemExit(
                    f"Unknown voice '{args.voice}' for {engine.id}. "
                    f"Choices: {', '.join(v.id for v in engine.voices)}"
                )
        try:
            module = get_engine_module(engine.id)
        except Exception as exc:  # noqa: BLE001
            failures.append(f"{engine.id}: failed to import engine: {exc}")
            continue

        for voice in voices:
            for prompt in prompts:
                dest = output_path(engine.id, voice.id, prompt.id)
                rel = dest.relative_to(ROOT).as_posix()
                extra: dict = {}
                old_entry = existing.get((engine.id, voice.id, prompt.id))
                if dest.exists() and not args.force:
                    print(f"[skip] {rel}", flush=True)
                    if old_entry:
                        extra = {
                            k: v
                            for k, v in old_entry.items()
                            if k not in BASE_ENTRY_KEYS
                        }
                else:
                    print(f"[generate] {rel}", flush=True)
                    try:
                        extra = module.synthesize(prompt, voice, dest) or {}
                    except Exception as exc:  # noqa: BLE001
                        failures.append(f"{engine.id}/{voice.id}/{prompt.id}: {exc}")
                        print(f"[error] {rel}: {exc}", file=sys.stderr, flush=True)
                        continue
                    generated += 1
                stats = audio_stats(dest)
                entry = build_entry(
                    engine,
                    voice,
                    prompt,
                    rel,
                    stats,
                    extra=extra,
                )
                if dest.exists() and not args.force and old_entry:
                    entry["generated_at"] = old_entry.get(
                        "generated_at", entry["generated_at"]
                    )
                existing[(engine.id, voice.id, prompt.id)] = entry
                upsert_entry(entry)
                status = "silent!" if is_silent(stats) else "ok"
                print(
                    f"[{status}] {rel} {stats['duration_sec']:.2f}s "
                    f"rms={stats['rms_dbfs']}dB",
                    flush=True,
                )

    if failures:
        print("\nFailures:", file=sys.stderr)
        for failure in failures:
            print(f"  - {failure}", file=sys.stderr)
        return 1
    print(f"\nGenerated {generated} clip(s).")
    return 0


def cmd_validate(_args: argparse.Namespace) -> int:
    prompts = load_prompts()
    expected = []
    for engine in ENGINES:
        for voice in engine.voices:
            for prompt in prompts:
                expected.append((engine, voice, prompt, output_path(engine.id, voice.id, prompt.id)))

    metadata = load_metadata()
    known = {
        (e.get("engine"), e.get("voice_id"), e.get("prompt_id")): e
        for e in metadata.get("entries", [])
    }
    problems: list[str] = []
    for engine, voice, prompt, path in expected:
        label = f"{engine.id}/{voice.id}/{prompt.id}"
        if not path.exists():
            problems.append(f"missing file: {label}")
            continue
        stats = audio_stats(path)
        if stats["sample_rate"] != 24000:
            problems.append(f"{label}: sample_rate={stats['sample_rate']} (expected 24000)")
        if stats["channels"] != 1:
            problems.append(f"{label}: channels={stats['channels']} (expected 1)")
        if stats["duration_sec"] < 0.4:
            problems.append(f"{label}: too short ({stats['duration_sec']}s)")
        if is_silent(stats):
            problems.append(f"{label}: near-silent (rms={stats['rms_dbfs']} dBFS)")
        if (engine.id, voice.id, prompt.id) not in known:
            problems.append(f"{label}: missing metadata entry")

    expected_keys = {(e.id, v.id, p.id) for e, v, p, _ in expected}
    extra_meta = set(known) - expected_keys
    for item in sorted(extra_meta):
        problems.append(f"metadata entry has no configured model: {item}")

    if problems:
        print("Validation failed:")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"Validation passed: {len(expected)} clips, all 24 kHz mono WAV with metadata.")
    return 0


def cmd_build(_args: argparse.Namespace) -> int:
    readme_path, index_path = write_report_files()
    print(f"Wrote {readme_path.relative_to(ROOT)} and {index_path.relative_to(ROOT)}")
    return 0


def cmd_list(_args: argparse.Namespace) -> int:
    prompts = load_prompts()
    print("Prompts:")
    for p in prompts:
        print(f"  {p.id}: {p.tamil}")
    print("\nEngines:")
    for engine in ENGINES:
        print(f"  {engine.id}: {engine.name} — {engine.model_id}")
        for voice in engine.voices:
            print(f"    - {voice.id}: {voice.name} ({voice.gender})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tamil-tts-comparison",
        description="Generate and compare Tamil TTS samples across five engines.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Generate audio samples")
    gen.add_argument(
        "--engine",
        default="all",
        help="Engine id or 'all' (default: all)",
    )
    gen.add_argument("--voice", help="Only this voice id")
    gen.add_argument("--prompt", help="Only this prompt id")
    gen.add_argument("--force", action="store_true", help="Overwrite existing audio")
    gen.set_defaults(func=cmd_generate)

    val = sub.add_parser("validate", help="Validate files and metadata")
    val.set_defaults(func=cmd_validate)

    lst = sub.add_parser("list", help="List prompts, engines and voices")
    lst.set_defaults(func=cmd_list)

    bld = sub.add_parser("build", help="Regenerate README.md and index.html")
    bld.set_defaults(func=cmd_build)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
