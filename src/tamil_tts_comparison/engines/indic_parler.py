from __future__ import annotations

import tempfile
from pathlib import Path

from ..audio import normalize_to_wav
from ..config import Voice
from ..prompts import Prompt
from ..spaces import make_client, predict_with_retry, save_gradio_audio

SPACE_IDS = (
    "eurekaamit/indic-parler-tts",
    "rverma0631/indic-parler-tts-test",
    "R910/IndicParler_TTS",
)


def synthesize(prompt: Prompt, voice: Voice, dest: Path) -> dict:
    if not voice.description:
        raise RuntimeError("Indic Parler-TTS requires a voice description")

    errors: list[str] = []
    for space_id in SPACE_IDS:
        try:
            client = make_client(space_id)
            result = predict_with_retry(
                client,
                "/generate_finetuned",
                attempts=2,
                delay=5.0,
                text=prompt.tamil,
                description=voice.description,
            )
            with tempfile.TemporaryDirectory() as tmp:
                raw = save_gradio_audio(result, Path(tmp) / "raw_audio")
                normalize_to_wav(raw, dest)
            return {
                "space": space_id,
                "voice_description": voice.description,
            }
        except Exception as exc:  # noqa: BLE001 - fall back to the next mirror Space
            errors.append(f"{space_id}: {exc}")
    raise RuntimeError("All Indic Parler Spaces failed:\n" + "\n".join(errors))
