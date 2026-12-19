from __future__ import annotations

import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf

from .config import SAMPLE_RATE


def normalize_to_wav(src: Path, dest: Path, sample_rate: int = SAMPLE_RATE) -> Path:
    """Convert any audio file to 24 kHz mono 16-bit PCM WAV using ffmpeg."""
    src = Path(src)
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dest = Path(tmp) / "out.wav"
        cmd = [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(src),
            "-ar",
            str(sample_rate),
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(tmp_dest),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(
                f"ffmpeg failed for {src}: {proc.stderr.strip() or proc.stdout.strip()}"
            )
        dest.write_bytes(tmp_dest.read_bytes())
    return dest


def audio_stats(path: Path) -> dict:
    data, sample_rate = sf.read(str(path), always_2d=True, dtype="float32")
    channels = int(data.shape[1])
    frames = int(data.shape[0])
    duration = frames / sample_rate if sample_rate else 0.0
    peak = float(np.max(np.abs(data))) if data.size else 0.0
    rms = float(np.sqrt(np.mean(np.square(data)))) if data.size else 0.0

    def dbfs(value: float) -> float | None:
        if value <= 0:
            return None
        return round(20.0 * math.log10(value), 2)

    return {
        "duration_sec": round(duration, 3),
        "sample_rate": int(sample_rate),
        "channels": channels,
        "peak_dbfs": dbfs(peak),
        "rms_dbfs": dbfs(rms),
        "bytes": int(Path(path).stat().st_size),
    }


def is_silent(stats: dict) -> bool:
    rms = stats.get("rms_dbfs")
    return rms is None or rms < -55.0
