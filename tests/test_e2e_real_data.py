from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "envi_cli.py"
REGISTRY = ROOT / "references" / "envi-recipes.v1.json"
pytestmark = pytest.mark.e2e


def _verify(recipe_id: str) -> dict[str, Any]:
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    data_root = Path(registry["data_root"])
    assert data_root.is_dir(), f"real data root is required: {data_root}"
    result = subprocess.run(
        [sys.executable, str(CLI), "verify", "--id", recipe_id, "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    assert report["data_checked"] is True
    assert report["verification_scope"] == "full"
    return report


def _metrics(report: dict[str, Any]) -> list[dict[str, Any]]:
    return [check["metrics"] for check in report["checks"] if check.get("metrics")]


def _counts(metrics: list[dict[str, Any]]) -> list[int]:
    return [
        item["count"] for metric in metrics for item in metric.get("value_counts", [])
    ]


def test_e06_6_ndvi_outlier_recompute() -> None:
    report = _verify("E06-6")
    assert report["verdict"] == "PASS"
    assert report["unresolved"] == []
    metrics = _metrics(report)
    assert any(metric.get("max_abs_diff") == 0 for metric in metrics)
    assert any(
        item["value"] == 0.8 and item["count"] == 1732
        for metric in metrics
        for item in metric.get("value_counts", [])
    )


def test_e06_1_ndvi_fvc_clip_and_classification() -> None:
    report = _verify("E06-1")
    assert report["verdict"] == "PASS"
    metrics = _metrics(report)
    assert any(metric.get("mismatch_count") == 0 for metric in metrics)
    assert {330375, 49135, 86696, 221490, 193736}.issubset(set(_counts(metrics)))


def test_e05_decision_tree_counts() -> None:
    report = _verify("E05")
    assert report["verdict"] == "PASS"
    metrics = _metrics(report)
    assert any(metric.get("mismatch_count") == 0 for metric in metrics)
    assert {45017, 15037, 174176, 13452, 11049}.issubset(set(_counts(metrics)))


def test_e06_3_ndwi_and_tm5_mask() -> None:
    report = _verify("E06-3")
    assert report["verdict"] == "PASS"
    metrics = _metrics(report)
    assert any(metric.get("max_abs_diff", 1) <= 1e-7 for metric in metrics)
    assert 894449 in _counts(metrics)


def test_e06_5_partial_and_modis_data_gap() -> None:
    report = _verify("E06-5")
    assert report["verdict"] == "PARTIAL"
    assert any(
        check["name"].startswith("absent:")
        and "MOD021KM" in check["name"]
        and check["status"] == "PASS"
        for check in report["checks"]
    )
    assert any(
        check["name"].startswith("exists:")
        and "MOD03" in check["name"]
        and check["status"] == "PASS"
        for check in report["checks"]
    )
