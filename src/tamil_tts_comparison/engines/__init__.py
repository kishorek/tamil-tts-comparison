from __future__ import annotations

import importlib
from types import ModuleType

ENGINE_MODULES = {
    "edge": "edge",
    "indicf5": "indicf5",
    "svara": "svara",
    "indic_parler": "indic_parler",
    "indic_speak": "indic_speak",
}


def get_engine_module(engine_id: str) -> ModuleType:
    if engine_id not in ENGINE_MODULES:
        raise KeyError(f"Unknown engine: {engine_id}")
    return importlib.import_module(f".{ENGINE_MODULES[engine_id]}", __name__)
