from __future__ import annotations

import os
import tempfile
from pathlib import Path

from ..audio import normalize_to_wav
from ..config import Voice, language_label
from ..prompts import Prompt
from ..spaces import make_client, predict_with_retry, save_gradio_audio

SPACE_IDS = (
    "kenpath/svara-tts",
    "hashilnk/svara-tts",
    "Bharatharatna/svara-tts",
    "ranveersankpal/svara-tts",
)


def synthesize(prompt: Prompt, voice: Voice, dest: Path) -> dict:
    explicit_space = os.environ.get("SVARA_SPACE")
    spaces = (explicit_space,) if explicit_space else SPACE_IDS
    errors: list[str] = []
    for space_id in spaces:
        try:
            client = make_client(space_id)
            result = predict_with_retry(
                client,
                "/generate_speech",
                attempts=1,
                language=language_label(),
                gender=voice.speaker,
                text=prompt.tamil,
                temperature=0.7,
                top_p=0.8,
                repetition_penalty=1.1,
                max_new_tokens=2048,
            )
            with tempfile.TemporaryDirectory() as tmp:
                raw = save_gradio_audio(result, Path(tmp) / "raw_audio")
                normalize_to_wav(raw, dest)
            return {"space": space_id, "voice_speaker": voice.speaker}
        except Exception as exc:  # noqa: BLE001 - try the next svara Space
            errors.append(f"{space_id}: {exc}")
    raise RuntimeError("All svara-TTS Spaces failed:\n" + "\n".join(errors))
