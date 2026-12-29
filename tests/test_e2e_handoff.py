from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "envi_cli.py"
GEO_ROOT = Path(r"C:\Users\rog\.config\opencode\skills\geo-practicum-report")
GEO_CLI = GEO_ROOT / "scripts" / "workflow_cli.py"
TEMPLATE = Path(r"D:\遥感基础技能集训实习_2026~2027第一学期\基础实习\模板.docx")
pytestmark = pytest.mark.e2e


def _run(
    command: list[str], cwd: Path, timeout: int = 180
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def test_route_verify_and_geo_workflow_handoff(tmp_path: Path) -> None:
    routed = _run(
        [
            sys.executable,
            str(CLI),
            "route",
            "--task",
            "NDVI 去除异常值 >1 0.8",
            "--json",
        ],
        ROOT,
    )
    assert routed.returncode == 0, routed.stdout + routed.stderr
    assert json.loads(routed.stdout)[0]["id"] == "E06-6"

    evidence = tmp_path / "envi_verify_report.json"
    verified = _run(
        [
            sys.executable,
            str(CLI),
            "verify",
            "--id",
            "E06-6",
            "--json",
            "--out",
            str(evidence),
        ],
        ROOT,
    )
    assert verified.returncode == 0, verified.stdout + verified.stderr
    assert json.loads(evidence.read_text(encoding="utf-8"))["verdict"] == "PASS"
    assert TEMPLATE.is_file(), f"real template is required: {TEMPLATE}"
    assert GEO_CLI.is_file(), f"geo workflow CLI is required: {GEO_CLI}"

    report = tmp_path / "report.docx"
    initialized = _run(
        [
            sys.executable,
            str(GEO_CLI),
            "init",
            "--report-dir",
            str(tmp_path),
            "--report",
            str(report),
            "--mode",
            "DRAFT",
            "--template",
            str(TEMPLATE),
            "--evidence",
            str(evidence),
        ],
        GEO_ROOT,
    )
    assert initialized.returncode == 0, initialized.stdout + initialized.stderr
    resumed = _run(
        [sys.executable, str(GEO_CLI), "resume", "--report-dir", str(tmp_path)],
        GEO_ROOT,
    )
    assert resumed.returncode == 0, resumed.stdout + resumed.stderr
    assert resumed.stdout.strip()
    checked = _run(
        [sys.executable, str(GEO_CLI), "verify", "--report-dir", str(tmp_path)],
        GEO_ROOT,
    )
    assert checked.returncode == 0, checked.stdout + checked.stderr

    state_path = tmp_path / ".geo-report" / "workflow.json"
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert str(evidence.resolve()) in {entry["path"] for entry in state["evidence"]}
