"""The project's settings, `pipelines/flow/flow.json`. Every key is optional."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

FLOW = Path("pipelines", "flow")
DROPS = FLOW / "drops"
POST = FLOW / "post-office"
SETTINGS = FLOW / "flow.json"


class ConfigError(Exception):
    """`flow.json` cannot be read as settings."""


@dataclass(frozen=True)
class Config:
    gate: str | None = None
    release_notes: str | None = None
    decision_records: str = "docs/adr"
    glossary: str | None = "GLOSSARY.md"
    knowledge: str | None = None
    not_stale: tuple[str, ...] = ()
    docs_only: tuple[str, ...] = ()  # paths the gate never reads
    docs_gate: str | None = None  # what runs in the gate's place for a commit of only those


def load(root: Path) -> Config:
    path = root / SETTINGS
    if not path.is_file():
        return Config()
    try:
        text = path.read_text("utf-8")
    except UnicodeDecodeError as exc:
        raise ConfigError(f"{SETTINGS.as_posix()}: {exc}") from exc
    return parse(text)


def parse(text: str) -> Config:
    try:
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ConfigError(f"{SETTINGS.as_posix()}: not a JSON object")
        unknown = set(data) - set(Config.__dataclass_fields__)
        if unknown:
            raise ConfigError(f"{SETTINGS.as_posix()}: unknown key(s) {', '.join(sorted(unknown))}")
        for key, value in data.items():
            if key in ("not_stale", "docs_only"):
                if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
                    raise ConfigError(f"{SETTINGS.as_posix()}: {key} is a list of paths")
                data[key] = tuple(value)
            elif not (isinstance(value, str) or (value is None and key in
                      ("gate", "docs_gate", "release_notes", "knowledge", "glossary"))):
                raise ConfigError(f"{SETTINGS.as_posix()}: {key} is a string")
    except json.JSONDecodeError as exc:
        raise ConfigError(f"{SETTINGS.as_posix()}: {exc}") from exc
    return Config(**data)
