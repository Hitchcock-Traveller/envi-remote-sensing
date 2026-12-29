"""Registry loading, validation, routing, and plan rendering for ENVI recipes."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "envi-recipes.v1"
SKILL_NAME = "envi-remote-sensing"
STATUSES = {"VERIFIED_COMPLETE", "VERIFIED_PARTIAL"}
RECIPE_FIELDS = (
    "id",
    "experiment",
    "title",
    "status",
    "aliases",
    "summary",
    "reference",
    "inputs",
    "outputs",
    "tools",
    "steps",
    "pitfalls",
    "verification",
    "caveats",
    "source_documents",
)


class RegistryError(ValueError):
    """Raise when a registry cannot be loaded or fails its contract."""


def _is_text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _source_hash_errors(
    source: dict[str, Any], label: str, check_hashes: bool
) -> list[str]:
    path_text = source.get("path")
    if not _is_text(path_text):
        return [f"{label}.path must be non-empty text"]
    expected = source.get("sha256")
    errors = []
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected):
        errors.append(f"{label}.sha256 must be 64 hexadecimal characters")
    if not check_hashes:
        return errors
    path = Path(str(path_text))
    if not path.is_file():
        errors.append(f"{label}.path does not exist: {path}")
    elif isinstance(expected, str) and _sha256(path) != expected.lower():
        errors.append(f"{label}.sha256 mismatch: {source.get('id')}")
    return errors


def _validate_sources(sources: object, check_hashes: bool) -> list[str]:
    if not isinstance(sources, list):
        return ["source_documents must be a list"]
    errors: list[str] = []
    seen: set[str] = set()
    for index, source in enumerate(sources):
        label = f"source_documents[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{label} must be an object")
            continue
        source_id = source.get("id")
        if not _is_text(source_id):
            errors.append(f"{label}.id must be non-empty text")
        elif source_id in seen:
            errors.append(f"duplicate source id: {source_id}")
        else:
            seen.add(str(source_id))
        errors.extend(_source_hash_errors(source, label, check_hashes))
    return errors


def _validate_recipe(
    recipe: dict[str, Any], index: int, source_ids: set[str], seen: set[str]
) -> list[str]:
    errors: list[str] = []
    recipe_id = recipe.get("id", f"recipes[{index}]")
    errors.extend(
        f"{recipe_id}: missing field {field}"
        for field in RECIPE_FIELDS
        if field not in recipe
    )
    if not _is_text(recipe_id):
        errors.append(f"recipes[{index}].id must be non-empty text")
    elif recipe_id in seen:
        errors.append(f"duplicate recipe id: {recipe_id}")
    else:
        seen.add(str(recipe_id))
    if recipe.get("status") not in STATUSES:
        errors.append(f"{recipe_id}: invalid status")
    aliases = recipe.get("aliases")
    if (
        not isinstance(aliases, list)
        or not aliases
        or not all(_is_text(a) for a in aliases)
    ):
        errors.append(f"{recipe_id}: aliases must contain non-empty text")
    if not _is_text(recipe.get("reference")):
        errors.append(f"{recipe_id}: reference must be non-empty text")
    if not isinstance(recipe.get("verification"), dict):
        errors.append(f"{recipe_id}: verification must be an object")
    linked = recipe.get("source_documents")
    if not isinstance(linked, list) or not linked:
        errors.append(f"{recipe_id}: source_documents must be a non-empty list")
    else:
        errors.extend(
            f"{recipe_id}: unknown source document {source_id}"
            for source_id in linked
            if source_id not in source_ids
        )
    return errors


def validate_registry(
    registry: dict[str, Any], *, check_hashes: bool = True
) -> list[str]:
    """Return all schema and optional source-hash errors in a registry."""
    errors: list[str] = []
    for key, expected in (("schema_version", SCHEMA_VERSION), ("skill", SKILL_NAME)):
        if registry.get(key) != expected:
            errors.append(f"{key} must be {expected}")
    errors.extend(
        f"{key} must be non-empty text"
        for key in ("created", "data_root")
        if not _is_text(registry.get(key))
    )
    sources = registry.get("source_documents")
    errors.extend(_validate_sources(sources, check_hashes))
    source_ids = {
        str(source.get("id"))
        for source in sources or []
        if isinstance(source, dict) and _is_text(source.get("id"))
    }
    recipes = registry.get("recipes")
    if not isinstance(recipes, list):
        return [*errors, "recipes must be a list"]
    seen: set[str] = set()
    for index, recipe in enumerate(recipes):
        if isinstance(recipe, dict):
            errors.extend(_validate_recipe(recipe, index, source_ids, seen))
        else:
            errors.append(f"recipes[{index}] must be an object")
    return errors


def load_registry(path: Path, *, check_hashes: bool = False) -> dict[str, Any]:
    """Load a UTF-8 registry and raise one consolidated error when invalid."""
    try:
        with path.open(encoding="utf-8") as stream:
            registry = json.load(stream)
    except (OSError, json.JSONDecodeError) as exc:
        msg = f"cannot load registry {path}: {exc}"
        raise RegistryError(msg) from exc
    if not isinstance(registry, dict):
        msg = "registry root must be an object"
        raise RegistryError(msg)
    errors = validate_registry(registry, check_hashes=check_hashes)
    if errors:
        raise RegistryError("\n".join(errors))
    return registry


def get_recipe(registry: dict[str, Any], recipe_id: str) -> dict[str, Any]:
    """Find a recipe by its exact identifier."""
    for recipe in registry["recipes"]:
        if recipe["id"] == recipe_id:
            return recipe
    msg = f"unknown recipe id: {recipe_id}"
    raise RegistryError(msg)


def _compact(text: str) -> str:
    return "".join(text.split()).casefold()


def route(
    registry: dict[str, Any], task: str, top: int | None = None
) -> list[tuple[int, dict[str, Any]]]:
    """Rank recipes by distinct case-insensitive alias substring matches."""
    folded = _compact(task)
    ranked: list[tuple[int, dict[str, Any]]] = []
    for recipe in registry["recipes"]:
        aliases = {_compact(alias) for alias in recipe["aliases"] if alias.strip()}
        score = sum(len(alias) for alias in aliases if alias and alias in folded)
        if score:
            ranked.append((score, recipe))
    ranked.sort(key=lambda item: -item[0])
    return ranked if top is None else ranked[:top]


def _plan_inputs(items: list[dict[str, Any]]) -> list[str]:
    return [f"- `{item['name']}`: `{item['path']}`" for item in items] or ["- 无"]


def render_plan(recipe: dict[str, Any]) -> str:
    """Render a self-contained Markdown task card for one recipe."""
    lines = [
        f"# {recipe['id']} · {recipe['title']}",
        "",
        "## 目标",
        recipe["summary"],
        "",
        "## 输入",
        *_plan_inputs(recipe["inputs"]),
        "",
        "## 输出",
        *_plan_inputs(recipe["outputs"]),
        "",
        "## 工具",
        "、".join(recipe["tools"]),
        "",
        "## 步骤",
    ]
    for step in recipe["steps"]:
        params = "；".join(step.get("params", []))
        suffix = f"（{params}）" if params else ""
        lines.append(f"{step['n']}. **{step['title']}**：{step['detail']}{suffix}")
    lines.extend(["", "## 坑与修复"])
    lines.extend(
        f"- {pitfall['symptom']} → {pitfall['fix']}（来源 {pitfall['source']}）"
        for pitfall in recipe["pitfalls"]
    )
    verification = recipe["verification"]
    lines.extend(["", "## 验证闸门", f"- 状态：{recipe['status']}"])
    lines.extend(
        f"- 必须存在：`{item}`" for item in verification.get("files_must_exist", [])
    )
    lines.extend(
        f"- 复算：{item['name']} / `{item['expr']}`"
        for item in verification.get("recompute", [])
    )
    lines.extend(
        [
            "",
            "## 交接命令",
            "```bash",
            (
                f"python scripts/envi_cli.py verify --id {recipe['id']} --json "
                "--out envi_verify_report.json"
            ),
            (
                "python <geo-practicum-report>/scripts/workflow_cli.py init "
                "--report-dir <报告目录> --report <报告.docx> --mode DRAFT "
                "--template <模板.docx> --evidence envi_verify_report.json"
            ),
            "```",
            "",
        ]
    )
    return "\n".join(lines)
