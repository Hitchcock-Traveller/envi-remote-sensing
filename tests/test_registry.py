from __future__ import annotations

import copy
import json
from typing import TYPE_CHECKING, Any

import pytest

from envi_registry import (
    RegistryError,
    get_recipe,
    load_registry,
    render_plan,
    validate_registry,
)

if TYPE_CHECKING:
    from pathlib import Path


def test_validate_registry_ok(registry: dict[str, Any]) -> None:
    assert validate_registry(registry, check_hashes=True) == []


def test_schema_and_required_fields(registry: dict[str, Any]) -> None:
    broken = copy.deepcopy(registry)
    broken["schema_version"] = "wrong"
    del broken["recipes"][0]["summary"]
    errors = validate_registry(broken, check_hashes=False)
    assert "schema_version must be envi-recipes.v1" in errors
    assert "E99: missing field summary" in errors


def test_duplicate_ids_and_empty_aliases(registry: dict[str, Any]) -> None:
    broken = copy.deepcopy(registry)
    broken["recipes"].append(copy.deepcopy(broken["recipes"][0]))
    broken["recipes"][0]["aliases"] = []
    errors = validate_registry(broken, check_hashes=False)
    assert "duplicate recipe id: E99" in errors
    assert "E99: aliases must contain non-empty text" in errors


def test_source_hash_mismatch(registry: dict[str, Any]) -> None:
    registry["source_documents"][0]["sha256"] = "0" * 64
    errors = validate_registry(registry, check_hashes=True)
    assert any("sha256 mismatch" in error for error in errors)


def test_source_missing_file(registry: dict[str, Any]) -> None:
    registry["source_documents"][0]["path"] = "Z:/not-present/source.md"
    errors = validate_registry(registry, check_hashes=True)
    assert any("does not exist" in error for error in errors)


def test_load_lookup_and_plan(registry_file: Path, registry: dict[str, Any]) -> None:
    loaded = load_registry(registry_file)
    assert get_recipe(loaded, "E99")["title"] == "合成 recipe"
    plan = render_plan(loaded["recipes"][0])
    assert "## 验证闸门" in plan
    assert "envi_verify_report.json" in plan
    with pytest.raises(RegistryError, match="unknown recipe"):
        get_recipe(loaded, "missing")
    assert registry["recipes"][0]["id"] == "E99"


def test_load_rejects_invalid_json(tmp_path: Path) -> None:
    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"schema_version": "wrong"}), encoding="utf-8")
    with pytest.raises(RegistryError):
        load_registry(path)
