from __future__ import annotations

import functools
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

from ..audio import normalize_to_wav
from ..config import CACHE_DIR, Voice
from ..prompts import Prompt

REPO_ID = "adidsh/indic-speak-int8-onnx"
GGUF_FILE = "gguf/indic-speak-q5_k_m.gguf"
LLAMA_TAG = "b13504"
LLAMA_URL = (
    f"https://github.com/ggml-org/llama.cpp/releases/download/{LLAMA_TAG}/"
    f"llama-{LLAMA_TAG}-bin-ubuntu-arm64.tar.gz"
)
SNAC_REPO = "hubertsiuzdak/snac_24khz"
SNAC_RE = re.compile(r"<\|snac_(\d+)\|>")
MAX_NEW_TOKENS = 1792

MODEL_FILES = (
    GGUF_FILE,
    "tokenizer.json",
    "vocos/__init__.py",
    "vocos/load.py",
    "vocos/model.py",
    "vocos/config.yaml",
    "vocos/best.pt",
)


def _llama_binary() -> Path:
    env_bin = os.environ.get("LLAMA_COMPLETION_BIN")
    if env_bin:
        path = Path(env_bin)
        if path.exists():
            return path
        raise FileNotFoundError(f"LLAMA_COMPLETION_BIN does not exist: {path}")

    local = CACHE_DIR / "llama" / f"llama-{LLAMA_TAG}" / "llama-completion"
    if local.exists():
        return local

    on_path = shutil.which("llama-completion")
    if on_path:
        return Path(on_path)

    if sys.platform.startswith("linux") and platform.machine() in {"aarch64", "arm64"}:
        _download_llama()
        return local

    raise FileNotFoundError(
        "llama-completion was not found. Install llama.cpp (e.g. `brew install "
        "llama.cpp` on macOS) or set LLAMA_COMPLETION_BIN=/path/to/llama-completion."
    )


def _download_llama() -> None:
    dest = CACHE_DIR / "llama"
    dest.mkdir(parents=True, exist_ok=True)
    archive = dest / f"llama-{LLAMA_TAG}-bin-ubuntu-arm64.tar.gz"
    if not archive.exists():
        tmp = archive.with_suffix(archive.suffix + ".part")
        with urllib.request.urlopen(LLAMA_URL) as response, open(tmp, "wb") as handle:
            shutil.copyfileobj(response, handle)
        tmp.replace(archive)
    with tarfile.open(archive, "r:gz") as tf:
        tf.extractall(dest)


@functools.lru_cache(maxsize=1)
def _model_files() -> dict[str, str]:
    from huggingface_hub import hf_hub_download

    return {
        name: hf_hub_download(repo_id=REPO_ID, filename=name)
        for name in MODEL_FILES
    }


def build_prompt_text(text: str, speaker: str, style: str = "") -> str:
    meta = f"<|speaker>{speaker}<speaker|>"
    if style.strip():
        meta += f"\n<|style>{style.strip()}<style|>"
    return (
        "<|start_of_human|><|begin_of_text|>"
        f"{meta}\n"
        f"{text}<|eot_id|><|end_of_human|><|start_of_ai|><|start_of_speech|>"
    )


def parse_snac_ids(output: str) -> tuple[list[int], bool]:
    ended = "<|end_of_speech|>" in output
    body = output.split("<|end_of_speech|>", 1)[0] if ended else output
    return [int(match.group(1)) for match in SNAC_RE.finditer(body)], ended


def ids_to_codes(snac_ids: list[int]):
    import torch

    if not snac_ids:
        raise ValueError("no SNAC tokens were generated")
    full = len(snac_ids) // 7 * 7
    if full == 0:
        raise ValueError("fewer than 7 SNAC tokens were generated")
    frames = np.array(snac_ids[:full], dtype=np.int64).reshape(-1, 7)
    frames = frames - (np.arange(7, dtype=np.int64) * 4096)
    valid = np.all((frames >= 0) & (frames < 4096), axis=1)
    frames = frames[valid]
    if len(frames) == 0:
        raise ValueError("no valid SNAC frames after de-interleaving")

    c0 = frames[:, 0]
    c1 = np.empty(len(frames) * 2, dtype=np.int64)
    c1[0::2] = frames[:, 1]
    c1[1::2] = frames[:, 4]
    c2 = np.empty(len(frames) * 4, dtype=np.int64)
    c2[0::4] = frames[:, 2]
    c2[1::4] = frames[:, 3]
    c2[2::4] = frames[:, 5]
    c2[3::4] = frames[:, 6]

    return [
        torch.from_numpy(x.copy()).long().unsqueeze(0)
        for x in (c0, c1, c2)
    ]


@functools.lru_cache(maxsize=1)
def _load_decoders():
    import torch

    # PyTorch 2.16 removed the torch.jit.script alias; snac only uses it as a
    # decorator, and eager execution works fine for the quantizer lookup.
    if not hasattr(torch.jit, "script"):
        torch.jit.script = lambda fn=None, *args, **kwargs: (
            fn if fn is not None else (lambda f: f)
        )
    from snac import SNAC

    torch.set_num_threads(min(2, os.cpu_count() or 2))
    files = _model_files()
    vocos_root = Path(files["vocos/load.py"]).parent.parent
    if str(vocos_root) not in sys.path:
        sys.path.insert(0, str(vocos_root))
    from vocos.load import load_vocos

    vocos = load_vocos(files["vocos/best.pt"], device="cpu")
    snac = SNAC.from_pretrained(SNAC_REPO).to("cpu").eval()
    return snac, vocos


def decode_snac_ids(snac_ids: list[int]) -> np.ndarray:
    import torch

    snac, vocos = _load_decoders()
    codes = ids_to_codes(snac_ids)
    with torch.no_grad():
        z_q = snac.quantizer.from_codes(codes)
        wav = vocos(z_q.float())
    return wav[0, 0].clamp(-1, 1).float().cpu().numpy()


def run_llama(
    text: str,
    speaker: str,
    max_new_tokens: int = MAX_NEW_TOKENS,
    seed: int = 1234,
    style: str = "",
    repeat_penalty: float = 1.0,
):
    binary = _llama_binary()
    model = _model_files()[GGUF_FILE]
    threads = min(2, os.cpu_count() or 2)
    with tempfile.TemporaryDirectory() as tmp:
        prompt_file = Path(tmp) / "prompt.txt"
        prompt_file.write_text(
            build_prompt_text(text, speaker, style), encoding="utf-8"
        )
        cmd = [
            str(binary),
            "-m",
            model,
            "-f",
            str(prompt_file),
            "-n",
            str(max_new_tokens),
            "--temp",
            "0.6",
            "--top-p",
            "0.9",
            "--top-k",
            "50",
            "--repeat-penalty",
            str(repeat_penalty),
            "--seed",
            str(seed),
            "--threads",
            str(threads),
            "-sp",
            "--no-display-prompt",
            "--no-perf",
            "--color",
            "off",
            "-c",
            "2048",
            "-b",
            "256",
            "-ub",
            "256",
            "--override-kv",
            "tokenizer.ggml.add_bos_token=bool:false",
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=1800,
        )
    if proc.returncode != 0:
        raise RuntimeError(
            f"llama-completion failed ({proc.returncode}):\n{proc.stderr[-2000:]}"
        )
    ids, ended = parse_snac_ids(proc.stdout)
    if not ids:
        ids, ended = parse_snac_ids(proc.stdout + "\n" + proc.stderr)
    if not ids:
        raise RuntimeError(
            "llama-completion produced no SNAC tokens.\n"
            f"stdout: {proc.stdout[:500]}\nstderr: {proc.stderr[-1000:]}"
        )
    return ids, ended


def synthesize(prompt: Prompt, voice: Voice, dest: Path) -> dict:
    base_seed = int(os.environ.get("INDIC_SPEAK_SEED", "1234"))
    max_attempts = int(os.environ.get("INDIC_SPEAK_ATTEMPTS", "2"))
    style = os.environ.get("INDIC_SPEAK_STYLE", "")
    repeat_penalty = float(os.environ.get("INDIC_SPEAK_REPEAT_PENALTY", "1.0"))
    attempts = [base_seed + i for i in range(max(1, max_attempts))]
    ids: list[int] = []
    ended = False
    used_seed = base_seed
    for used_seed in attempts:
        ids, ended = run_llama(
            prompt.tamil,
            voice.speaker,
            seed=used_seed,
            style=style,
            repeat_penalty=repeat_penalty,
        )
        if ended:
            break
    wav = decode_snac_ids(ids)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / "raw.wav"
        sf.write(str(raw), wav, 24000)
        normalize_to_wav(raw, dest)
    return {
        "voice_speaker": voice.speaker,
        "runtime": "llama.cpp + SNAC quantizer + fine-tuned Vocos",
        "quantization": "q5_k_m GGUF",
        "seed": used_seed,
        **({"style": style} if style else {}),
        **({"repeat_penalty": repeat_penalty} if repeat_penalty != 1.0 else {}),
        "max_new_tokens": MAX_NEW_TOKENS,
        "hit_max_tokens": not ended,
        "snac_token_count": len(ids),
    }
