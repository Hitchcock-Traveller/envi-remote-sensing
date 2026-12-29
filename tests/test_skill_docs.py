from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from envi_registry import validate_registry

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "SKILL.md"
REGISTRY = ROOT / "references" / "envi-recipes.v1.json"
EXPECTED_IDS = {
    "E01",
    "E02",
    "E03",
    "E04",
    "E05",
    *(f"E06-{index}" for index in range(1, 7)),
}


def _frontmatter_value(block: str, key: str) -> str:
    lines = block.splitlines()
    for index, line in enumerate(lines):
        if not line.startswith(f"{key}:"):
            continue
        raw = line.split(":", 1)[1].strip()
        if raw not in {">", "|", ">-", "|-"}:
            return raw.strip("\"'")
        collected: list[str] = []
        for follow in lines[index + 1 :]:
            if follow and not follow[0].isspace():
                break
            if follow.strip():
                collected.append(follow.strip())
        return " ".join(collected)
    return ""


def _skill_parts() -> tuple[str, str]:
    text = SKILL.read_text(encoding="utf-8")
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    end = text.find("\n---", 4)
    assert end > 0, "SKILL.md frontmatter must have a closing delimiter"
    return text[:end], text


def test_skill_frontmatter_and_line_budget() -> None:
    assert SKILL.is_file(), "content worker has not landed SKILL.md"
    block, text = _skill_parts()
    assert _frontmatter_value(block, "name") == "envi-remote-sensing"
    assert _frontmatter_value(block, "version"), "version is required"
    description = _frontmatter_value(block, "description")
    segments = [
        segment.strip(" \t\"'。.!！")
        for segment in re.split(r"[，,；;、\n]+", description)
        if len(segment.strip()) >= 2
    ]
    assert len(segments) >= 10, f"only {len(segments)} trigger-ish segments: {segments}"
    assert len(text.splitlines()) <= 250


def test_every_skill_reference_exists() -> None:
    assert SKILL.is_file(), "content worker has not landed SKILL.md"
    text = SKILL.read_text(encoding="utf-8")
    references = set(re.findall(r"references/[A-Za-z0-9_./-]+", text))
    assert references, "SKILL.md must list reference files"
    missing = [
        reference for reference in sorted(references) if not (ROOT / reference).exists()
    ]
    assert not missing, f"missing references: {missing}"


def _real_registry() -> dict[str, Any]:
    assert REGISTRY.is_file(), "content worker has not landed envi-recipes.v1.json"
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def test_registry_ids_references_and_real_source_hashes() -> None:
    registry = _real_registry()
    assert {recipe["id"] for recipe in registry["recipes"]} == EXPECTED_IDS
    assert len(registry["recipes"]) == 11
    missing = [
        recipe["reference"]
        for recipe in registry["recipes"]
        if not (ROOT / recipe["reference"]).is_file()
    ]
    assert not missing, f"missing recipe references: {missing}"
    assert validate_registry(registry, check_hashes=True) == []


def test_readme_and_decisions_exist() -> None:
    assert (ROOT / "README.md").is_file(), "content worker has not landed README.md"
    assert (ROOT / "decisions.md").is_file(), (
        "content worker has not landed decisions.md"
    )
