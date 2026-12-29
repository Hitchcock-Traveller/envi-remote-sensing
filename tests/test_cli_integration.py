from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "envi_cli.py"
ROUTE_CASES = [
    ("E01", "太湖 叶绿素a 反演"),
    ("E02", "RSEI 遥感生态指数"),
    ("E03", "像元二分 植被覆盖度 北京"),
    ("E04", "高光谱 目标探测 CEM"),
    ("E05", "决策树分类"),
    ("E06-1", "二滩 植被提取 最大似然"),
    ("E06-2", "Landsat LST 地表温度反演"),
    ("E06-3", "NDWI 水体提取"),
    ("E06-4", "QuickBird 阴影检测"),
    ("E06-5", "MODIS 气溶胶反演"),
    ("E06-6", "NDVI 去除异常值 >1 0.8"),
]
IDS = [item[0] for item in ROUTE_CASES]


def run_cli(*arguments: str, timeout: int = 60) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *arguments],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def test_validate_real_registry() -> None:
    result = run_cli("validate")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "REGISTRY_OK recipes=11 sources=14" in result.stdout


def test_list_has_eleven_recipes() -> None:
    result = run_cli("list")
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(result.stdout.strip().splitlines()) == 11


@pytest.mark.parametrize(("expected", "task"), ROUTE_CASES)
def test_route_representative_tasks(expected: str, task: str) -> None:
    result = run_cli("route", "--task", task, "--top", "1", "--json")
    assert result.returncode == 0, result.stdout + result.stderr
    assert json.loads(result.stdout)[0]["id"] == expected


def test_show_and_plan() -> None:
    show = run_cli("show", "--id", "E06-6", "--json")
    assert show.returncode == 0, show.stdout + show.stderr
    assert json.loads(show.stdout)["id"] == "E06-6"
    plan = run_cli("plan", "--id", "E06-6")
    assert plan.returncode == 0, plan.stdout + plan.stderr
    assert "## 验证闸门" in plan.stdout
    assert "workflow_cli.py init" in plan.stdout


@pytest.mark.parametrize("recipe_id", IDS)
def test_verify_no_data_all_recipes(recipe_id: str) -> None:
    result = run_cli("verify", "--id", recipe_id, "--no-data", "--json")
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(result.stdout)
    assert report["id"] == recipe_id
    assert report["verdict"] in {"PASS", "PARTIAL"}
    assert report["mode"] == "no_data"
    assert report["verification_scope"] == "source_only"
    assert report["data_checked"] is False
    assert report["data_verdict"] == "NOT_RUN"
    assert report["recompute_count"] == 0
    assert all(check["status"] == "PASS" for check in report["checks"])


def test_verify_data_mode_fields_and_exit_codes(tmp_path: Path) -> None:
    full = run_cli("verify", "--id", "E06-6", "--json")
    assert full.returncode == 0, full.stdout + full.stderr
    report = json.loads(full.stdout)
    assert report["mode"] == "data"
    assert report["verification_scope"] == "full"
    assert report["data_checked"] is True
    assert report["data_verdict"] == "PASS"
    assert report["recompute_count"] == 1
    broken = run_cli("verify", "--id", "E06-6", "--json", "--data-root", str(tmp_path))
    assert broken.returncode == 1, broken.stdout + broken.stderr
    assert json.loads(broken.stdout)["verdict"] == "FAIL"
    unknown = run_cli("verify", "--id", "E99", "--json")
    assert unknown.returncode == 2
