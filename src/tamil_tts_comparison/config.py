from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
AUDIO_DIR = ROOT / "audio"
CACHE_DIR = ROOT / ".cache"
METADATA_PATH = ROOT / "metadata.json"
PROMPTS_PATH = ROOT / "prompts.json"
REFERENCE_DIR = ROOT / "assets" / "reference"

SAMPLE_RATE = 24000


@dataclass(frozen=True)
class Voice:
    id: str
    name: str
    gender: str
    speaker: str
    description: str | None = None
    reference_audio: str | None = None
    reference_text: str | None = None


@dataclass(frozen=True)
class Engine:
    id: str
    name: str
    model_id: str
    provider: str
    license: str
    local_fit: str
    notes: str
    source_url: str
    voices: tuple[Voice, ...]


INDICF5_REF_FILE = "indicf5_tam_f_happy_00001.wav"
INDICF5_REF_URL = (
    "https://github.com/AI4Bharat/IndicF5/raw/refs/heads/main/"
    "prompts/TAM_F_HAPPY_00001.wav"
)
INDICF5_REF_TEXT = (
    "நான் நெனச்ச மாதிரியே அமேசான்ல பெரிய தள்ளுபடி வந்திருக்கு. "
    "கம்மி காசுக்கே அந்தப் புது சேம்சங் மாடல வாங்கிடலாம்."
)

ENGINES: tuple[Engine, ...] = (
    Engine(
        id="edge",
        name="Edge TTS",
        model_id="Microsoft Neural TTS (ta-IN voices)",
        provider="Local edge-tts client (Microsoft online service)",
        license="Microsoft Azure Speech service terms; unofficial client",
        local_fit="Negligible (network client)",
        notes=(
            "Uses Microsoft's online neural voices. Very fast and stable, "
            "but not an open-weight model; treat outputs as evaluation samples."
        ),
        source_url="https://github.com/rany2/edge-tts",
        voices=(
            Voice(
                id="pallavi",
                name="Pallavi",
                gender="female",
                speaker="ta-IN-PallaviNeural",
            ),
            Voice(
                id="valluvar",
                name="Valluvar",
                gender="male",
                speaker="ta-IN-ValluvarNeural",
            ),
        ),
    ),
    Engine(
        id="indicf5",
        name="IndicF5",
        model_id="ai4bharat/IndicF5",
        provider="HF Space: ai4bharat/IndicF5",
        license="MIT",
        local_fit="~1.4 GB weights (fits 16 GB M1 Pro)",
        notes=(
            "Zero-shot voice cloning from a short reference clip. "
            "Uses the official Tamil female prompt TAM_F_HAPPY_00001."
        ),
        source_url="https://huggingface.co/ai4bharat/IndicF5",
        voices=(
            Voice(
                id="tam-female",
                name="TAM_F (reference)",
                gender="female",
                speaker="TAM_F_HAPPY_00001",
                description="Voice cloning from the official Tamil female prompt",
                reference_audio=INDICF5_REF_FILE,
                reference_text=INDICF5_REF_TEXT,
            ),
        ),
    ),
    Engine(
        id="svara",
        name="svara-TTS v1",
        model_id="kenpath/svara-tts-v1",
        provider="HF Space: kenpath/svara-tts",
        license="Apache-2.0",
        local_fit="Official weights 13.2 GB (needs 32 GB); 4-bit MLX/GGUF available",
        notes=(
            "Orpheus-style 3B model with emotion/style tags. "
            "Generated through the official demo Space."
        ),
        source_url="https://huggingface.co/kenpath/svara-tts-v1",
        voices=(
            Voice(
                id="female",
                name="Svara Female",
                gender="female",
                speaker="Female",
            ),
            Voice(
                id="male",
                name="Svara Male",
                gender="male",
                speaker="Male",
            ),
        ),
    ),
    Engine(
        id="indic_parler",
        name="Indic Parler-TTS",
        model_id="ai4bharat/indic-parler-tts",
        provider="HF Space: eurekaamit/indic-parler-tts (community demo)",
        license="Apache-2.0",
        local_fit="~3.8 GB weights (fits 16 GB M1 Pro)",
        notes=(
            "Voice is controlled by an English text description. The official "
            "Space is paused, so a community Space serving the same checkpoint "
            "is used. Male voice uses cross-lingual speaker Karan because the "
            "model card lists only female Tamil speakers (Jaya, Kavitha)."
        ),
        source_url="https://huggingface.co/ai4bharat/indic-parler-tts",
        voices=(
            Voice(
                id="jaya",
                name="Jaya",
                gender="female",
                speaker="Jaya",
                description=(
                    "Jaya speaks at a moderate pace and pitch, with a clear, "
                    "neutral tone and no emotional emphasis. The recording is "
                    "very high quality with no background noise."
                ),
            ),
            Voice(
                id="karan",
                name="Karan",
                gender="male",
                speaker="Karan",
                description=(
                    "Karan speaks at a moderate pace and pitch, with a clear, "
                    "neutral tone and no emotional emphasis. The recording is "
                    "very high quality with no background noise."
                ),
            ),
        ),
    ),
    Engine(
        id="indic_speak",
        name="Indic-Speak",
        model_id="bodhan-ai/indic-speak (q5_k_m GGUF derivative)",
        provider="Local llama.cpp + Vocos (adidsh/indic-speak-int8-onnx)",
        license="Indic Open Model License v1.0 (attribution required)",
        local_fit="~3 GB total (fits 16 GB M1 Pro)",
        notes=(
            "Official model is gated; local inference uses the community "
            "q5_k_m GGUF and fine-tuned Vocos decoder. Built with Indic-Speak "
            "from Bodhan AI / AI4Bharat."
        ),
        source_url="https://huggingface.co/adidsh/indic-speak-int8-onnx",
        voices=(
            Voice(
                id="anitha",
                name="Anitha",
                gender="female",
                speaker="Anitha",
            ),
            Voice(
                id="arun",
                name="Arun",
                gender="male",
                speaker="Arun",
            ),
        ),
    ),
)

ENGINE_BY_ID = {engine.id: engine for engine in ENGINES}
ENGINE_ORDER = [engine.id for engine in ENGINES]


def output_path(engine_id: str, voice_id: str, prompt_id: str) -> Path:
    return AUDIO_DIR / engine_id / voice_id / f"{prompt_id}.wav"


def language_label() -> str:
    return "Tamil (தமிழ்)"
