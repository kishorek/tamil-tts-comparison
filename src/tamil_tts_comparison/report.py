from __future__ import annotations

import html
from pathlib import Path

from .config import (
    ENGINES,
    ENGINE_BY_ID,
    METADATA_PATH,
    PROMPTS_PATH,
    ROOT,
    Engine,
)
from .metadata import load_metadata
from .prompts import load_prompts

GITHUB_REPO = "kishorek/tamil-tts-comparison"
GITHUB_BRANCH = "main"
PAGES_URL = f"https://kishorek.github.io/{GITHUB_REPO.split('/')[1]}/"
REPO_URL = f"https://github.com/{GITHUB_REPO}"
RAW_BASE = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_BRANCH}"


def _entries_by_prompt(metadata: dict) -> dict[str, list[dict]]:
    grouped: dict[str, list[dict]] = {}
    for entry in metadata.get("entries", []):
        grouped.setdefault(entry["prompt_id"], []).append(entry)
    return grouped


def _duration(entry: dict) -> str:
    return f"{entry.get('duration_sec', 0):.2f} s"


def _voice_label(entry: dict) -> str:
    gender = entry.get("gender", "")
    return f"{entry.get('voice', '')} ({gender})" if gender else entry.get("voice", "")


def build_readme(metadata: dict) -> str:
    prompts = load_prompts()
    grouped = _entries_by_prompt(metadata)
    entries = metadata.get("entries", [])
    engines_present = {e["engine"] for e in entries}
    voice_ids = {(e["engine"], e["voice_id"]) for e in entries}
    total_duration = sum(e.get("duration_sec", 0) for e in entries)
    generated_at = metadata.get("generated_at") or "unknown"

    lines: list[str] = []
    lines.append("# Tamil TTS Comparison")
    lines.append("")
    lines.append(
        "The same three Tamil prompts, spoken by five TTS engines, with every "
        "clip kept in the repository so you can listen and compare."
    )
    lines.append("")
    lines.append(f"**Interactive gallery:** {PAGES_URL}")
    lines.append("")
    lines.append(
        f"`{len(engines_present)}` engines · `{len(voice_ids)}` voices · "
        f"`{len(entries)}` clips · `{total_duration:.1f} s` of audio · "
        "24 kHz mono 16-bit PCM WAV"
    )
    lines.append("")
    lines.append(f"_Last generated: {generated_at}_")
    lines.append("")
    lines.append("## Prompts")
    lines.append("")
    lines.append("| ID | Focus | Tamil | English |")
    lines.append("|---|---|---|---|")
    for prompt in prompts:
        lines.append(
            f"| `{prompt.id}` | {prompt.focus} | {prompt.tamil} | {prompt.english} |"
        )
    lines.append("")
    lines.append("## Engines at a glance")
    lines.append("")
    lines.append(
        "| Engine | Model | Provider | Fits a 16 GB M1 Pro? | License |"
    )
    lines.append("|---|---|---|---|---|")
    for engine in ENGINES:
        lines.append(
            f"| [{engine.name}]({engine.source_url}) | `{engine.model_id}` | "
            f"{engine.provider} | {engine.local_fit} | {engine.license} |"
        )
    lines.append("")
    lines.append("### Engine notes")
    lines.append("")
    for engine in ENGINES:
        lines.append(f"- **{engine.name}** — {engine.notes}")
    lines.append("")
    lines.append("## Listen")
    lines.append("")
    lines.append(
        f"Open the [static gallery]({PAGES_URL}) (`index.html` in this repo) "
        "to play the clips. GitHub's Markdown renderer strips inline audio "
        "tags, so the table links to the gallery player and to each WAV file."
    )
    lines.append("")
    for number, prompt in enumerate(prompts, start=1):
        lines.append(f"### {number}. {prompt.title} (`{prompt.id}`)")
        lines.append("")
        lines.append(f"> **Tamil:** {prompt.tamil}")
        lines.append(">")
        lines.append(f"> **English:** {prompt.english}")
        lines.append(">")
        lines.append(f"> **Focus:** {prompt.focus}")
        lines.append("")
        prompt_entries = grouped.get(prompt.id, [])
        if not prompt_entries:
            lines.append("_No samples generated yet._")
            lines.append("")
            continue
        lines.append("| Engine | Voice | Duration | Listen |")
        lines.append("|---|---|---|---|")
        for entry in prompt_entries:
            rel = entry["file"]
            engine_name = entry.get("engine_name", entry.get("engine", ""))
            lines.append(
                f"| {engine_name} | {_voice_label(entry)} | {_duration(entry)} | "
                f"[Play in gallery]({PAGES_URL}#prompt-{prompt.id}) · "
                f"[WAV]({rel}) |"
            )
        lines.append("")
    lines.append("## How the samples were made")
    lines.append("")
    lines.append(
        "- Prompts are fixed in [`prompts.json`](prompts.json); each engine "
        "synthesizes all three prompts for every configured voice."
    )
    lines.append(
        "- Every clip is converted to 24 kHz, mono, 16-bit PCM WAV. No loudness "
        "normalization is applied, so levels reflect each engine's raw output "
        "(see `peak_dbfs` / `rms_dbfs` in [`metadata.json`](metadata.json))."
    )
    lines.append(
        "- **Edge TTS** uses `edge-tts` with the `ta-IN-PallaviNeural` and "
        "`ta-IN-ValluvarNeural` voices."
    )
    lines.append(
        "- **IndicF5** clones the official Tamil female prompt "
        "`TAM_F_HAPPY_00001.wav` (included under `assets/reference/`) through "
        "the official `ai4bharat/IndicF5` Space."
    )
    lines.append(
        "- **svara-TTS v1** uses the official `kenpath/svara-tts` Space when "
        "ZeroGPU quota is available, otherwise a community Space serving the "
        "same checkpoint; the Space used is recorded in `metadata.json`."
    )
    lines.append(
        "- **Indic Parler-TTS** uses a community Space serving "
        "`ai4bharat/indic-parler-tts` because the official demo is paused. "
        "Voices are selected by an English description; Jaya is the recommended "
        "Tamil female voice, and Karan is a cross-lingual male speaker because "
        "the model card lists only female Tamil speakers."
    )
    lines.append(
        "- **Indic-Speak** runs locally with `llama.cpp` using the community "
        "`q5_k_m` GGUF (`adidsh/indic-speak-int8-onnx`) and its fine-tuned "
        "Vocos decoder. Generation starts at seed 1234 (retries advance the seed "
        "when a clip reaches the 1792-token cap; see `seed` in "
        "`metadata.json`), temperature 0.6, top-p 0.9 and top-k 50. The "
        "Arun/news clip also uses the preview `news` style and repeat penalty "
        "1.1 to avoid a runaway generation (recorded in `metadata.json`). The "
        "GGUF + Vocos footprint is about 3 GB, which fits a 16 GB M1 Pro."
    )
    lines.append(
        "- Space generations are remote and non-deterministic, so re-running "
        "them may produce different audio; local Indic-Speak is seeded."
    )
    lines.append("")
    lines.append("## Reproduce")
    lines.append("")
    lines.append("```bash")
    lines.append("uv sync --extra local")
    lines.append("hf auth login  # optional, helps with gated models / ZeroGPU quota")
    lines.append("uv run --extra local tamil-tts-comparison list")
    lines.append("uv run --extra local tamil-tts-comparison generate --engine edge")
    lines.append("uv run --extra local tamil-tts-comparison generate --engine indicf5")
    lines.append("uv run --extra local tamil-tts-comparison generate --engine svara")
    lines.append("uv run --extra local tamil-tts-comparison generate --engine indic_parler")
    lines.append("uv run --extra local tamil-tts-comparison generate --engine indic_speak")
    lines.append("# or everything: --engine all")
    lines.append("uv run --extra local tamil-tts-comparison validate")
    lines.append("uv run --extra local tamil-tts-comparison build")
    lines.append("```")
    lines.append("")
    lines.append(
        "The local Indic-Speak engine downloads the llama.cpp arm64 release on "
        "Linux aarch64, or uses `llama-completion` from `PATH` / "
        "`LLAMA_COMPLETION_BIN` (on macOS: `brew install llama.cpp`). Model "
        "weights are cached by `huggingface_hub`; they are not stored in git."
    )
    lines.append("")
    lines.append("## Repository layout")
    lines.append("")
    lines.append("```text")
    lines.append("audio/<engine>/<voice>/<prompt>.wav   generated samples")
    lines.append("assets/reference/                     IndicF5 Tamil reference clip")
    lines.append("prompts.json                          the three Tamil prompts")
    lines.append("metadata.json                         per-clip details and levels")
    lines.append("index.html                            static GitHub Pages gallery")
    lines.append("src/tamil_tts_comparison/             generation CLI and engines")
    lines.append("tests/                                unit tests")
    lines.append("```")
    lines.append("")
    lines.append("## Licensing and attribution")
    lines.append("")
    lines.append(
        "Code in this repository is released under the MIT License (see "
        "[`LICENSE`](LICENSE) and [`NOTICE.md`](NOTICE.md)). Generated audio is "
        "subject to the terms of the model or service that produced it:"
    )
    lines.append("")
    lines.append(
        "- **Edge TTS** — unofficial client for Microsoft's online neural TTS. "
        "Not an open-weight model; use of the service and outputs is subject to "
        "Microsoft's terms. Included for evaluation only."
    )
    lines.append(
        "- **IndicF5** — MIT (`ai4bharat/IndicF5`). Reference clip from the "
        "AI4Bharat IndicF5 repository."
    )
    lines.append("- **svara-TTS v1** — Apache-2.0 (`kenpath/svara-tts-v1`).")
    lines.append("- **Indic Parler-TTS** — Apache-2.0 (`ai4bharat/indic-parler-tts`).")
    lines.append(
        "- **Indic-Speak** — Indic Open Model License v1.0. "
        "**Built with Indic-Speak from Bodhan AI / AI4Bharat.** Local inference "
        "uses the community derivative `adidsh/indic-speak-int8-onnx`; the "
        "required attribution applies to any redistribution or demo built from "
        "these samples."
    )
    lines.append("")
    lines.append(
        "No MOS or ASR scores are claimed here; these are listening samples, "
        "not a formal benchmark."
    )
    lines.append("")
    return "\n".join(lines)


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def build_index(metadata: dict) -> str:
    prompts = load_prompts()
    grouped = _entries_by_prompt(metadata)
    entries = metadata.get("entries", [])
    engines_present = {e["engine"] for e in entries}
    voice_ids = {(e["engine"], e["voice_id"]) for e in entries}
    total_duration = sum(e.get("duration_sec", 0) for e in entries)
    generated_at = metadata.get("generated_at") or "unknown"

    prompt_cards: list[str] = []
    for prompt in prompts:
        prompt_cards.append(
            f'<li><a href="#prompt-{_esc(prompt.id)}">'
            f'<span class="prompt-id">{_esc(prompt.id)}</span>'
            f'<span class="prompt-title">{_esc(prompt.title)}</span></a></li>'
        )

    summary_rows: list[str] = []
    for engine in ENGINES:
        present = "yes" if engine.id in engines_present else "pending"
        summary_rows.append(
            f'<tr data-engine="{_esc(engine.id)}">'
            f'<th scope="row"><a href="{_esc(engine.source_url)}">{_esc(engine.name)}</a>'
            f'<span class="status">{present}</span></th>'
            f'<td><code>{_esc(engine.model_id)}</code></td>'
            f'<td>{_esc(engine.provider)}</td>'
            f'<td>{_esc(engine.local_fit)}</td>'
            f'<td>{_esc(engine.license)}</td>'
            "</tr>"
        )

    prompt_sections: list[str] = []
    for number, prompt in enumerate(prompts, start=1):
        prompt_entries = grouped.get(prompt.id, [])
        cards: list[str] = []
        for engine in ENGINES:
            engine_entries = [e for e in prompt_entries if e["engine"] == engine.id]
            if not engine_entries:
                continue
            voice_rows: list[str] = []
            for entry in engine_entries:
                rel = _esc(entry["file"])
                label = (
                    f"{engine.name} {entry.get('voice', '')} "
                    f"({entry.get('gender', '')}): {prompt.title}"
                )
                voice_rows.append(
                    '<li class="voice-row">'
                    '<div class="voice-meta">'
                    f'<span class="voice-name">{_esc(entry.get("voice", ""))}</span>'
                    f'<span class="voice-gender">{_esc(entry.get("gender", ""))}</span>'
                    f'<span class="voice-duration">{_duration(entry)}</span>'
                    "</div>"
                    f'<audio controls preload="none" src="{rel}" '
                    f'aria-label="{_esc(label)}"></audio>'
                    f'<a class="download" href="{rel}" download>Download WAV</a>'
                    "</li>"
                )
            cards.append(
                f'<section class="engine-card" '
                f'aria-labelledby="title-{_esc(engine.id)}-{_esc(prompt.id)}">'
                f'<header class="card-head"><h4 id="title-{_esc(engine.id)}-{_esc(prompt.id)}">'
                f'{_esc(engine.name)}</h4>'
                f'<p class="model-id">{_esc(engine.model_id)}</p></header>'
                f'<ul class="voice-list">{"".join(voice_rows)}</ul>'
                "</section>"
            )
        if not cards:
            cards.append('<p class="empty">No samples generated yet.</p>')
        prompt_sections.append(
            f'<article class="prompt-block" id="prompt-{_esc(prompt.id)}" '
            f'aria-labelledby="prompt-title-{_esc(prompt.id)}">'
            '<header class="prompt-head">'
            f'<p class="eyebrow">Prompt {number:02d} · {_esc(prompt.focus)}</p>'
            f'<h3 id="prompt-title-{_esc(prompt.id)}">{_esc(prompt.title)}</h3>'
            f'<p class="tamil" lang="ta">{_esc(prompt.tamil)}</p>'
            f'<p class="translation">{_esc(prompt.english)}</p>'
            "</header>"
            f'<div class="engine-grid">{"".join(cards)}</div>'
            "</article>"
        )

    engine_notes = "".join(
        f'<li><strong>{_esc(engine.name)}</strong> — {_esc(engine.notes)}</li>'
        for engine in ENGINES
    )

    return (
        PAGE_TEMPLATE.replace("{{title}}", "Tamil TTS Comparison")
        .replace("{{description}}", "Listen to the same three Tamil prompts across five TTS engines.")
        .replace("{{pages_url}}", _esc(PAGES_URL))
        .replace("{{repo_url}}", _esc(REPO_URL))
        .replace("{{generated_at}}", _esc(generated_at))
        .replace("{{engine_count}}", str(len(engines_present)))
        .replace("{{voice_count}}", str(len(voice_ids)))
        .replace("{{clip_count}}", str(len(entries)))
        .replace("{{total_duration}}", f"{total_duration:.1f}")
        .replace("{{prompt_links}}", "".join(prompt_cards))
        .replace("{{summary_rows}}", "".join(summary_rows))
        .replace("{{prompt_sections}}", "".join(prompt_sections))
        .replace("{{engine_notes}}", engine_notes)
    )


CSS = """
:root {
  color-scheme: light dark;
  --bg: #f6f0e5;
  --surface: #fffdf8;
  --surface-2: #efe7d8;
  --ink: #1e1915;
  --muted: #5d5147;
  --line: #d8cbb9;
  --accent: #9b3a29;
  --accent-ink: #6f2418;
  --teal: #225e59;
  --focus: #0b57d0;
  --radius: 10px;
  --max: 1120px;
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #15120f;
    --surface: #1e1a16;
    --surface-2: #2a241e;
    --ink: #f4ede2;
    --muted: #c0b3a2;
    --line: #3d342b;
    --accent: #e58a73;
    --accent-ink: #ffb7a5;
    --teal: #7fc7bd;
    --focus: #8ab4ff;
  }
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--ink);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", "Noto Sans Tamil", sans-serif;
  line-height: 1.55;
  -webkit-font-smoothing: antialiased;
}
a { color: var(--accent-ink); text-underline-offset: 0.16em; }
a:hover { text-decoration-thickness: 2px; }
a:focus-visible, audio:focus-visible, button:focus-visible {
  outline: 3px solid var(--focus);
  outline-offset: 2px;
}
.skip-link {
  position: absolute; left: -999px; top: 0; z-index: 10;
  background: var(--surface); color: var(--ink); padding: 0.6rem 1rem;
}
.skip-link:focus { left: 1rem; top: 1rem; }
.wrap { width: min(100% - 2rem, var(--max)); margin-inline: auto; }
.site-header {
  border-bottom: 1px solid var(--line);
  padding: clamp(2.2rem, 6vw, 4.5rem) 0 2rem;
  background: var(--surface);
}
.eyebrow {
  margin: 0 0 0.5rem;
  color: var(--accent-ink);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}
h1, h2, h3, h4 {
  font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, "Noto Serif", serif;
  line-height: 1.15;
  margin: 0;
  font-weight: 600;
}
h1 { font-size: clamp(2.1rem, 5vw, 3.6rem); max-width: 18ch; letter-spacing: -0.02em; }
.lede { margin: 1rem 0 0; max-width: 62ch; font-size: clamp(1rem, 1.6vw, 1.2rem); color: var(--muted); }
.facts {
  display: flex; flex-wrap: wrap; gap: 0.75rem 1.5rem;
  margin: 1.7rem 0 0; padding: 1rem 0 0; border-top: 1px solid var(--line);
}
.facts div { display: flex; align-items: baseline; gap: 0.4rem; }
.facts dt { color: var(--muted); font-size: 0.85rem; }
.facts dd { margin: 0; font-weight: 700; font-variant-numeric: tabular-nums; }
main { padding-block: 2.2rem 3rem; }
section + section { margin-top: 2.6rem; }
h2 { font-size: clamp(1.5rem, 3vw, 2rem); margin-bottom: 0.85rem; }
h3 { font-size: clamp(1.35rem, 2.6vw, 1.8rem); }
h4 { font-size: 1.15rem; }
.tamil {
  font-family: "Noto Sans Tamil", "Latha", "Nirmala UI", "Tamil Sangam MN", system-ui, sans-serif;
  font-size: clamp(1.15rem, 2.2vw, 1.45rem);
  line-height: 1.7;
  margin: 0.65rem 0 0.35rem;
}
.translation { margin: 0; color: var(--muted); }
.prompt-jump ul { list-style: none; display: flex; flex-wrap: wrap; gap: 0.6rem; margin: 0 0 1.5rem; padding: 0; }
.prompt-jump a {
  display: inline-flex; gap: 0.5rem; align-items: center;
  text-decoration: none; border: 1px solid var(--line); border-radius: 999px;
  padding: 0.42rem 0.9rem; background: var(--surface); font-weight: 600;
}
.prompt-jump a:hover { border-color: var(--accent); }
.prompt-id { color: var(--muted); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.78rem; }
.prompt-block { padding-top: 1.6rem; border-top: 1px solid var(--line); }
.prompt-block + .prompt-block { margin-top: 2.4rem; }
.prompt-head { margin-bottom: 1.1rem; }
.engine-grid {
  display: grid; gap: 1rem;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 330px), 1fr));
  align-items: start;
}
.engine-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  padding: 0.95rem 1rem 0.7rem;
}
.card-head { border-bottom: 1px solid var(--line); padding-bottom: 0.65rem; }
.model-id {
  margin: 0.25rem 0 0; color: var(--muted); font-size: 0.8rem;
  overflow-wrap: anywhere;
}
.voice-list { list-style: none; margin: 0; padding: 0; }
.voice-row { padding: 0.75rem 0; }
.voice-row + .voice-row { border-top: 1px dashed var(--line); }
.voice-meta { display: flex; align-items: baseline; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 0.35rem; }
.voice-name { font-weight: 700; }
.voice-gender { color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.08em; }
.voice-duration { margin-left: auto; color: var(--muted); font-size: 0.85rem; font-variant-numeric: tabular-nums; }
audio { width: 100%; height: 40px; display: block; }
.download { display: inline-block; margin-top: 0.35rem; font-size: 0.82rem; }
.table-wrap { overflow-x: auto; border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); }
table { border-collapse: collapse; width: 100%; min-width: 760px; font-size: 0.9rem; }
th, td { text-align: left; padding: 0.7rem 0.85rem; vertical-align: top; border-bottom: 1px solid var(--line); }
thead th { background: var(--surface-2); font-size: 0.78rem; letter-spacing: 0.06em; text-transform: uppercase; color: var(--muted); }
tbody tr:last-child th, tbody tr:last-child td { border-bottom: 0; }
tbody th { font-family: inherit; font-weight: 700; }
.status { display: block; font-weight: 400; font-size: 0.72rem; color: var(--teal); text-transform: uppercase; letter-spacing: 0.07em; }
code, .mono { font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.86em; overflow-wrap: anywhere; }
.notes { margin: 0.9rem 0 0; padding-left: 1.2rem; color: var(--muted); }
.notes li + li { margin-top: 0.35rem; }
.method p { max-width: 70ch; }
.empty { color: var(--muted); }
footer { border-top: 1px solid var(--line); padding: 1.3rem 0 2.2rem; color: var(--muted); font-size: 0.88rem; background: var(--surface); }
footer p { margin: 0.35rem 0; max-width: 80ch; }
@media (max-width: 560px) {
  .wrap { width: min(100% - 1.2rem, var(--max)); }
  .facts { gap: 0.5rem 1rem; }
  .engine-card { padding: 0.85rem 0.8rem 0.6rem; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
}
"""

PAGE_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{{title}}</title>
  <meta name="description" content="{{description}}">
  <style>{{css}}</style>
</head>
<body>
  <a class="skip-link" href="#listen">Skip to samples</a>
  <header class="site-header">
    <div class="wrap">
      <p class="eyebrow">Tamil TTS listening lab</p>
      <h1>Five Tamil voices, same three prompts.</h1>
      <p class="lede">An open listening gallery for comparing Edge TTS, IndicF5,
        svara-TTS v1, Indic Parler-TTS and a local Indic-Speak run on the same
        Tamil sentences.</p>
      <dl class="facts">
        <div><dt>Engines</dt><dd>{{engine_count}}</dd></div>
        <div><dt>Voices</dt><dd>{{voice_count}}</dd></div>
        <div><dt>Clips</dt><dd>{{clip_count}}</dd></div>
        <div><dt>Audio</dt><dd>{{total_duration}} s</dd></div>
        <div><dt>Format</dt><dd>24 kHz mono WAV</dd></div>
      </dl>
    </div>
  </header>
  <main class="wrap">
    <section id="engines" aria-labelledby="engines-heading">
      <h2 id="engines-heading">Engines at a glance</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th scope="col">Engine</th>
              <th scope="col">Model</th>
              <th scope="col">Provider</th>
              <th scope="col">Fits a 16 GB M1 Pro?</th>
              <th scope="col">License</th>
            </tr>
          </thead>
          <tbody>{{summary_rows}}</tbody>
        </table>
      </div>
      <ul class="notes">{{engine_notes}}</ul>
    </section>

    <section id="listen" aria-labelledby="listen-heading">
      <h2 id="listen-heading">Listen and compare</h2>
      <nav class="prompt-jump" aria-label="Prompt sections">
        <ul>{{prompt_links}}</ul>
      </nav>
      {{prompt_sections}}
    </section>

    <section id="method" class="method" aria-labelledby="method-heading">
      <h2 id="method-heading">How the samples were made</h2>
      <p>Each prompt is synthesized once per configured voice. All clips are
        converted to 24 kHz mono 16-bit PCM WAV with no loudness normalization.
        Edge TTS MP3s and remote Space outputs are resampled; the local
        Indic-Speak run uses a q5_k_m GGUF with temperature 0.6, top-p 0.9 and
        top-k 50 (seed defaults to 1234; see <code>metadata.json</code> for the
        seed each clip used).</p>
      <p>Remote Space generations are non-deterministic, so reruns can differ.
        These are listening samples, not MOS or ASR benchmark results. See the
        repository README and <code>metadata.json</code> for details and
        licensing/attribution.</p>
    </section>
  </main>
  <footer>
    <div class="wrap">
      <p>Tamil TTS Comparison · generated {{generated_at}} · code MIT licensed.</p>
      <p>Built with Indic-Speak from Bodhan AI / AI4Bharat. Audio outputs remain
        subject to each model or service's terms.</p>
      <p><a href="{{repo_url}}">Source and sample files on GitHub</a></p>
    </div>
  </footer>
</body>
</html>
""".replace("{{css}}", CSS)


def write_report_files(metadata_path: Path = METADATA_PATH) -> tuple[Path, Path]:
    metadata = load_metadata(metadata_path)
    readme_path = ROOT / "README.md"
    index_path = ROOT / "index.html"
    readme_path.write_text(build_readme(metadata), encoding="utf-8")
    index_path.write_text(build_index(metadata), encoding="utf-8")
    return readme_path, index_path
