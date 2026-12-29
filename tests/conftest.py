from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

if TYPE_CHECKING:
    from collections.abc import Callable

    from numpy.typing import NDArray


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.fixture
def recipe() -> dict[str, Any]:
    return {
        "id": "E99",
        "experiment": "合成实验",
        "title": "合成 recipe",
        "status": "VERIFIED_COMPLETE",
        "aliases": ["NDVI", "异常值"],
        "summary": "用于单元测试。",
        "reference": "references/fixture.md",
        "inputs": [{"name": "input", "path": "input.dat", "notes": ""}],
        "outputs": [{"name": "output", "path": "output.dat", "notes": ""}],
        "tools": ["波段运算"],
        "steps": [
            {"n": 1, "title": "计算", "detail": "执行合成计算", "params": ["x=1"]}
        ],
        "pitfalls": [{"symptom": "错误", "fix": "修复", "source": "S99"}],
        "verification": {
            "recompute": [],
            "files_must_exist": [],
            "files_must_be_absent": [],
        },
        "caveats": [],
        "source_documents": ["S99"],
    }


@pytest.fixture
def registry(tmp_path: Path, recipe: dict[str, Any]) -> dict[str, Any]:
    source = tmp_path / "source.md"
    source.write_text("证据", encoding="utf-8")
    return {
        "schema_version": "envi-recipes.v1",
        "skill": "envi-remote-sensing",
        "created": "2026-12-29",
        "data_root": str(tmp_path),
        "source_documents": [
            {
                "id": "S99",
                "path": str(source),
                "sha256": _sha256(source),
                "role": "fixture",
            }
        ],
        "recipes": [recipe],
    }


@pytest.fixture
def registry_file(tmp_path: Path, registry: dict[str, Any]) -> Path:
    path = tmp_path / "registry.json"
    path.write_text(json.dumps(registry, ensure_ascii=False), encoding="utf-8")
    return path


@pytest.fixture
def envi_factory(
    tmp_path: Path,
) -> Callable[[str, NDArray[Any], str, int], Path]:
    def write(name: str, array: NDArray[Any], interleave: str, code: int) -> Path:
        canonical = np.asarray(array)
        if canonical.ndim != 3:
            msg = "fixture array must be (lines, samples, bands)"
            raise ValueError(msg)
        if interleave == "bsq":
            stored = canonical.transpose(2, 0, 1)
        elif interleave == "bil":
            stored = canonical.transpose(0, 2, 1)
        elif interleave == "bip":
            stored = canonical
        else:
            raise ValueError(interleave)
        dtype = {1: "u1", 2: "<i2", 3: "<i4", 4: "<f4", 5: "<f8", 12: "<u2"}[code]
        data = tmp_path / f"{name}.dat"
        stored.astype(dtype).tofile(data)
        lines, samples, bands = canonical.shape
        header = (
            "ENVI\n"
            "description = {\n synthetic fixture}\n"
            f"samples = {samples}\nlines = {lines}\nbands = {bands}\n"
            f"interleave = {interleave}\ndata type = {code}\nbyte order = 0\n"
            "header offset = 0\nband names = {\n red, green, blue, nir}\n"
        )
        data.with_suffix(".hdr").write_text(header, encoding="utf-8")
        return data

    return write
