from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .config import ENGINE_ORDER, METADATA_PATH, SAMPLE_RATE, Engine, Voice
from .prompts import Prompt, load_prompts


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_metadata(path: Path = METADATA_PATH) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    prompts = load_prompts()
    return {
        "schema_version": 1,
        "generated_at": None,
        "format": {
            "container": "wav",
            "codec": "pcm_s16le",
            "sample_rate": SAMPLE_RATE,
            "channels": 1,
        },
        "prompts": [
            {
                "id": p.id,
                "title": p.title,
                "tamil": p.tamil,
                "english": p.english,
                "focus": p.focus,
            }
            for p in prompts
        ],
        "entries": [],
    }


def _sort_key(entry: dict):
    engine_order = {engine_id: i for i, engine_id in enumerate(ENGINE_ORDER)}
    return (
        engine_order.get(entry.get("engine"), 99),
        entry.get("voice", ""),
        entry.get("prompt_id", ""),
    )


def upsert_entry(entry: dict, path: Path = METADATA_PATH) -> None:
    data = load_metadata(path)
    entries = [
        e
        for e in data.get("entries", [])
        if not (
            e.get("engine") == entry.get("engine")
            and e.get("voice_id") == entry.get("voice_id")
            and e.get("prompt_id") == entry.get("prompt_id")
        )
    ]
    entries.append(entry)
    entries.sort(key=_sort_key)
    data["entries"] = entries
    data["generated_at"] = now_iso()
    data["prompts"] = [
        {
            "id": p.id,
            "title": p.title,
            "tamil": p.tamil,
            "english": p.english,
            "focus": p.focus,
        }
        for p in load_prompts()
    ]
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def build_entry(
    engine: Engine,
    voice: Voice,
    prompt: Prompt,
    relative_file: str,
    stats: dict,
    extra: dict | None = None,
) -> dict:
    entry = {
        "engine": engine.id,
        "engine_name": engine.name,
        "model": engine.model_id,
        "provider": engine.provider,
        "voice_id": voice.id,
        "voice": voice.name,
        "gender": voice.gender,
        "prompt_id": prompt.id,
        "text": prompt.tamil,
        "file": relative_file,
        "duration_sec": stats["duration_sec"],
        "sample_rate": stats["sample_rate"],
        "channels": stats["channels"],
        "peak_dbfs": stats["peak_dbfs"],
        "rms_dbfs": stats["rms_dbfs"],
        "bytes": stats["bytes"],
        "generated_at": now_iso(),
    }
    if voice.description:
        entry["voice_description"] = voice.description
    if voice.reference_audio:
        entry["reference_audio"] = f"assets/reference/{voice.reference_audio}"
    if extra:
        entry.update(extra)
    return entry
