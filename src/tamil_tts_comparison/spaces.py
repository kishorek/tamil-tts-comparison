from __future__ import annotations

import shutil
import time
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf
from gradio_client import Client, handle_file
from huggingface_hub import get_token

from .config import CACHE_DIR


def make_client(space_id: str) -> Client:
    token = get_token()
    cache = CACHE_DIR / "gradio"
    cache.mkdir(parents=True, exist_ok=True)
    kwargs = {"verbose": False, "download_files": str(cache)}
    if token:
        kwargs["token"] = token
    return Client(space_id, **kwargs)


def predict_with_retry(
    client: Client, api_name: str, *, attempts: int = 3, delay: float = 4.0, **kwargs
):
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            return client.predict(api_name=api_name, **kwargs)
        except Exception as exc:  # noqa: BLE001 - surface the original error at the end
            last_error = exc
            if attempt < attempts:
                time.sleep(delay * attempt)
    assert last_error is not None
    raise last_error


def _find_path(obj) -> Path | None:
    if isinstance(obj, (str, Path)):
        path = Path(obj)
        if path.exists():
            return path
    if isinstance(obj, dict):
        if obj.get("path"):
            path = Path(obj["path"])
            if path.exists():
                return path
    if isinstance(obj, (list, tuple)):
        for item in obj:
            found = _find_path(item)
            if found:
                return found
    return None


def save_gradio_audio(result, dest: Path) -> Path:
    """Copy or write the audio returned by gradio_client to a raw file path."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)

    if (
        isinstance(result, (tuple, list))
        and len(result) == 2
        and isinstance(result[0], (int, float))
        and hasattr(result[1], "shape")
    ):
        sf.write(str(dest), np.asarray(result[1], dtype=np.float32), int(result[0]))
        return dest

    source = _find_path(result)
    if source is None:
        raise RuntimeError(f"Could not find an audio file in result: {result!r}")
    shutil.copyfile(source, dest)
    return dest


def download_file(url: str, dest: Path) -> Path:
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url) as response, open(tmp, "wb") as handle:
        shutil.copyfileobj(response, handle)
    tmp.replace(dest)
    return dest


def file_input(path: Path):
    return handle_file(str(path))
