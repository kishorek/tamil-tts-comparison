from __future__ import annotations

import tempfile
from pathlib import Path

from ..audio import normalize_to_wav
from ..config import INDICF5_REF_FILE, INDICF5_REF_URL, REFERENCE_DIR, Voice
from ..prompts import Prompt
from ..spaces import (
    download_file,
    file_input,
    make_client,
    predict_with_retry,
    save_gradio_audio,
)

SPACE_ID = "ai4bharat/IndicF5"


def synthesize(prompt: Prompt, voice: Voice, dest: Path) -> dict:
    if not voice.reference_text or not voice.reference_audio:
        raise RuntimeError("IndicF5 requires a reference audio file and reference text")
    ref_audio = download_file(INDICF5_REF_URL, REFERENCE_DIR / INDICF5_REF_FILE)
    client = make_client(SPACE_ID)
    result = predict_with_retry(
        client,
        "/synthesize_speech",
        attempts=3,
        delay=6.0,
        text=prompt.tamil,
        ref_audio=file_input(ref_audio),
        ref_text=voice.reference_text,
    )
    with tempfile.TemporaryDirectory() as tmp:
        raw = save_gradio_audio(result, Path(tmp) / "raw_audio")
        normalize_to_wav(raw, dest)
    return {
        "space": SPACE_ID,
        "reference_audio": f"assets/reference/{INDICF5_REF_FILE}",
        "reference_text": voice.reference_text,
    }
