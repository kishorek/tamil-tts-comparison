from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .config import PROMPTS_PATH


@dataclass(frozen=True)
class Prompt:
    id: str
    title: str
    tamil: str
    english: str
    focus: str


def load_prompts(path: Path = PROMPTS_PATH) -> list[Prompt]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [Prompt(**item) for item in data]
