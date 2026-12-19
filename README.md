# Tamil TTS Comparison

The same three Tamil prompts, spoken by five TTS engines, with every clip kept in the repository so you can listen and compare.

**Interactive gallery:** https://kishorek.github.io/tamil-tts-comparison/

`5` engines · `9` voices · `27` clips · `130.1 s` of audio · 24 kHz mono 16-bit PCM WAV

_Last generated: 2026-12-19T13:43:45+00:00_

## Prompts

| ID | Focus | Tamil | English |
|---|---|---|---|
| `greeting` | Plain Tamil, natural greeting | வணக்கம்! இன்று நாம் தமிழ் குரல் தொழில்நுட்பத்தை ஒப்பிட்டுப் பார்க்கிறோம். | Hello! Today we compare Tamil voice technology. |
| `news` | Formal sentence with a numeric time | சென்னையில் நாளை காலை 9:30 மணிக்கு புதிய தொடருந்து சேவை தொடங்குகிறது. | A new train service starts in Chennai tomorrow at 9:30 AM. |
| `classroom` | Tamil-English code-switching with technical terms | இன்று science வகுப்பில் photosynthesis பற்றி படிப்போம். | Today in science class we will learn about photosynthesis. |

## Engines at a glance

| Engine | Model | Provider | Fits a 16 GB M1 Pro? | License |
|---|---|---|---|---|
| [Edge TTS](https://github.com/rany2/edge-tts) | `Microsoft Neural TTS (ta-IN voices)` | Local edge-tts client (Microsoft online service) | Negligible (network client) | Microsoft Azure Speech service terms; unofficial client |
| [IndicF5](https://huggingface.co/ai4bharat/IndicF5) | `ai4bharat/IndicF5` | HF Space: ai4bharat/IndicF5 | ~1.4 GB weights (fits 16 GB M1 Pro) | MIT |
| [svara-TTS v1](https://huggingface.co/kenpath/svara-tts-v1) | `kenpath/svara-tts-v1` | HF Space: kenpath/svara-tts | Official weights 13.2 GB (needs 32 GB); 4-bit MLX/GGUF available | Apache-2.0 |
| [Indic Parler-TTS](https://huggingface.co/ai4bharat/indic-parler-tts) | `ai4bharat/indic-parler-tts` | HF Space: eurekaamit/indic-parler-tts (community demo) | ~3.8 GB weights (fits 16 GB M1 Pro) | Apache-2.0 |
| [Indic-Speak](https://huggingface.co/adidsh/indic-speak-int8-onnx) | `bodhan-ai/indic-speak (q5_k_m GGUF derivative)` | Local llama.cpp + Vocos (adidsh/indic-speak-int8-onnx) | ~3 GB total (fits 16 GB M1 Pro) | Indic Open Model License v1.0 (attribution required) |

### Engine notes

- **Edge TTS** — Uses Microsoft's online neural voices. Very fast and stable, but not an open-weight model; treat outputs as evaluation samples.
- **IndicF5** — Zero-shot voice cloning from a short reference clip. Uses the official Tamil female prompt TAM_F_HAPPY_00001.
- **svara-TTS v1** — Orpheus-style 3B model with emotion/style tags. Generated through the official demo Space.
- **Indic Parler-TTS** — Voice is controlled by an English text description. The official Space is paused, so a community Space serving the same checkpoint is used. Male voice uses cross-lingual speaker Karan because the model card lists only female Tamil speakers (Jaya, Kavitha).
- **Indic-Speak** — Official model is gated; local inference uses the community q5_k_m GGUF and fine-tuned Vocos decoder. Built with Indic-Speak from Bodhan AI / AI4Bharat.

## Listen

Open the [static gallery](https://kishorek.github.io/tamil-tts-comparison/) (`index.html` in this repo) to play the clips. GitHub's Markdown renderer strips inline audio tags, so the table links to the gallery player and to each WAV file.

### 1. Greeting (`greeting`)

> **Tamil:** வணக்கம்! இன்று நாம் தமிழ் குரல் தொழில்நுட்பத்தை ஒப்பிட்டுப் பார்க்கிறோம்.
>
> **English:** Hello! Today we compare Tamil voice technology.
>
> **Focus:** Plain Tamil, natural greeting

| Engine | Voice | Duration | Listen |
|---|---|---|---|
| Edge TTS | Pallavi (female) | 5.52 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/edge/pallavi/greeting.wav) |
| Edge TTS | Valluvar (male) | 5.33 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/edge/valluvar/greeting.wav) |
| IndicF5 | TAM_F (reference) (female) | 4.19 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/indicf5/tam-female/greeting.wav) |
| svara-TTS v1 | Svara Female (female) | 5.46 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/svara/female/greeting.wav) |
| svara-TTS v1 | Svara Male (male) | 4.52 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/svara/male/greeting.wav) |
| Indic Parler-TTS | Jaya (female) | 3.85 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/indic_parler/jaya/greeting.wav) |
| Indic Parler-TTS | Karan (male) | 4.43 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/indic_parler/karan/greeting.wav) |
| Indic-Speak | Anitha (female) | 5.38 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/indic_speak/anitha/greeting.wav) |
| Indic-Speak | Arun (male) | 5.38 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-greeting) · [WAV](audio/indic_speak/arun/greeting.wav) |

### 2. News with numbers (`news`)

> **Tamil:** சென்னையில் நாளை காலை 9:30 மணிக்கு புதிய தொடருந்து சேவை தொடங்குகிறது.
>
> **English:** A new train service starts in Chennai tomorrow at 9:30 AM.
>
> **Focus:** Formal sentence with a numeric time

| Engine | Voice | Duration | Listen |
|---|---|---|---|
| Edge TTS | Pallavi (female) | 6.02 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/edge/pallavi/news.wav) |
| Edge TTS | Valluvar (male) | 5.98 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/edge/valluvar/news.wav) |
| IndicF5 | TAM_F (reference) (female) | 3.71 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/indicf5/tam-female/news.wav) |
| svara-TTS v1 | Svara Female (female) | 6.83 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/svara/female/news.wav) |
| svara-TTS v1 | Svara Male (male) | 7.34 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/svara/male/news.wav) |
| Indic Parler-TTS | Jaya (female) | 5.25 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/indic_parler/jaya/news.wav) |
| Indic Parler-TTS | Karan (male) | 5.49 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/indic_parler/karan/news.wav) |
| Indic-Speak | Anitha (female) | 6.06 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/indic_speak/anitha/news.wav) |
| Indic-Speak | Arun (male) | 4.78 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-news) · [WAV](audio/indic_speak/arun/news.wav) |

### 3. Code-mixed classroom (`classroom`)

> **Tamil:** இன்று science வகுப்பில் photosynthesis பற்றி படிப்போம்.
>
> **English:** Today in science class we will learn about photosynthesis.
>
> **Focus:** Tamil-English code-switching with technical terms

| Engine | Voice | Duration | Listen |
|---|---|---|---|
| Edge TTS | Pallavi (female) | 3.77 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/edge/pallavi/classroom.wav) |
| Edge TTS | Valluvar (male) | 3.62 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/edge/valluvar/classroom.wav) |
| IndicF5 | TAM_F (reference) (female) | 2.30 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/indicf5/tam-female/classroom.wav) |
| svara-TTS v1 | Svara Female (female) | 4.10 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/svara/female/classroom.wav) |
| svara-TTS v1 | Svara Male (male) | 5.63 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/svara/male/classroom.wav) |
| Indic Parler-TTS | Jaya (female) | 3.06 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/indic_parler/jaya/classroom.wav) |
| Indic Parler-TTS | Karan (male) | 3.68 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/indic_parler/karan/classroom.wav) |
| Indic-Speak | Anitha (female) | 4.35 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/indic_speak/anitha/classroom.wav) |
| Indic-Speak | Arun (male) | 4.10 s | [Play in gallery](https://kishorek.github.io/tamil-tts-comparison/#prompt-classroom) · [WAV](audio/indic_speak/arun/classroom.wav) |

## How the samples were made

- Prompts are fixed in [`prompts.json`](prompts.json); each engine synthesizes all three prompts for every configured voice.
- Every clip is converted to 24 kHz, mono, 16-bit PCM WAV. No loudness normalization is applied, so levels reflect each engine's raw output (see `peak_dbfs` / `rms_dbfs` in [`metadata.json`](metadata.json)).
- **Edge TTS** uses `edge-tts` with the `ta-IN-PallaviNeural` and `ta-IN-ValluvarNeural` voices.
- **IndicF5** clones the official Tamil female prompt `TAM_F_HAPPY_00001.wav` (included under `assets/reference/`) through the official `ai4bharat/IndicF5` Space.
- **svara-TTS v1** uses the official `kenpath/svara-tts` Space when ZeroGPU quota is available, otherwise a community Space serving the same checkpoint; the Space used is recorded in `metadata.json`.
- **Indic Parler-TTS** uses a community Space serving `ai4bharat/indic-parler-tts` because the official demo is paused. Voices are selected by an English description; Jaya is the recommended Tamil female voice, and Karan is a cross-lingual male speaker because the model card lists only female Tamil speakers.
- **Indic-Speak** runs locally with `llama.cpp` using the community `q5_k_m` GGUF (`adidsh/indic-speak-int8-onnx`) and its fine-tuned Vocos decoder. Generation starts at seed 1234 (retries advance the seed when a clip reaches the 1792-token cap; see `seed` in `metadata.json`), temperature 0.6, top-p 0.9 and top-k 50. The Arun/news clip also uses the preview `news` style and repeat penalty 1.1 to avoid a runaway generation (recorded in `metadata.json`). The GGUF + Vocos footprint is about 3 GB, which fits a 16 GB M1 Pro.
- Space generations are remote and non-deterministic, so re-running them may produce different audio; local Indic-Speak is seeded.

## Reproduce

```bash
uv sync --extra local
hf auth login  # optional, helps with gated models / ZeroGPU quota
uv run --extra local tamil-tts-comparison list
uv run --extra local tamil-tts-comparison generate --engine edge
uv run --extra local tamil-tts-comparison generate --engine indicf5
uv run --extra local tamil-tts-comparison generate --engine svara
uv run --extra local tamil-tts-comparison generate --engine indic_parler
uv run --extra local tamil-tts-comparison generate --engine indic_speak
# or everything: --engine all
uv run --extra local tamil-tts-comparison validate
uv run --extra local tamil-tts-comparison build
```

The local Indic-Speak engine downloads the llama.cpp arm64 release on Linux aarch64, or uses `llama-completion` from `PATH` / `LLAMA_COMPLETION_BIN` (on macOS: `brew install llama.cpp`). Model weights are cached by `huggingface_hub`; they are not stored in git.

## Repository layout

```text
audio/<engine>/<voice>/<prompt>.wav   generated samples
assets/reference/                     IndicF5 Tamil reference clip
prompts.json                          the three Tamil prompts
metadata.json                         per-clip details and levels
index.html                            static GitHub Pages gallery
src/tamil_tts_comparison/             generation CLI and engines
tests/                                unit tests
```

## Licensing and attribution

Code in this repository is released under the MIT License (see [`LICENSE`](LICENSE) and [`NOTICE.md`](NOTICE.md)). Generated audio is subject to the terms of the model or service that produced it:

- **Edge TTS** — unofficial client for Microsoft's online neural TTS. Not an open-weight model; use of the service and outputs is subject to Microsoft's terms. Included for evaluation only.
- **IndicF5** — MIT (`ai4bharat/IndicF5`). Reference clip from the AI4Bharat IndicF5 repository.
- **svara-TTS v1** — Apache-2.0 (`kenpath/svara-tts-v1`).
- **Indic Parler-TTS** — Apache-2.0 (`ai4bharat/indic-parler-tts`).
- **Indic-Speak** — Indic Open Model License v1.0. **Built with Indic-Speak from Bodhan AI / AI4Bharat.** Local inference uses the community derivative `adidsh/indic-speak-int8-onnx`; the required attribution applies to any redistribution or demo built from these samples.

No MOS or ASR scores are claimed here; these are listening samples, not a formal benchmark.
