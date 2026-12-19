from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path

import edge_tts

from ..audio import normalize_to_wav
from ..config import Voice
from ..prompts import Prompt


async def _save(text: str, speaker: str, out: Path) -> None:
    communicate = edge_tts.Communicate(
        text,
        speaker,
        rate="+0%",
        volume="+0%",
        pitch="+0Hz",
    )
    await communicate.save(str(out))


def synthesize(prompt: Prompt, voice: Voice, dest: Path) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.mp3"
        asyncio.run(_save(prompt.tamil, voice.speaker, raw))
        normalize_to_wav(raw, dest)
    return {"voice_speaker": voice.speaker}
