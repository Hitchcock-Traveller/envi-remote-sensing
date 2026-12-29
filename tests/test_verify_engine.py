from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import pytest

from envi_verify import (
    SafeExpressionError,
    evaluate_expression,
    run_recompute,
    verify_recipe,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from numpy.typing import NDArray


def test_allowed_expression_functions() -> None:
    values = np.array([-2.0, 0.8, np.nan])
    result = evaluate_expression(
        "where(isfinite(b1), clip(abs(floor(b1)), 0, 1), nan)", {"b1": values}
    )
    assert result[0] == 1
    assert result[1] == 0
    assert np.isnan(result[2])
    bits = evaluate_expression("(b1 > 0) & (b1 < 1)", {"b1": values})
    assert bits.tolist() == [False, True, False]


@pytest.mark.parametrize(
    "expression",
    [
        "__import__('os')",
        "b1.__class__",
        "b1[0]",
        "open('x')",
        "unknown + 1",
        "(lambda: 1)()",
        "int(b1)",
        "b1.astype(float64())",
    ],
)
def test_malicious_or_unsupported_expressions(expression: str) -> None:
    with pytest.raises(SafeExpressionError):
        evaluate_expression(expression, {"b1": np.array([1.0])})


def test_float_casts_and_astype_are_allowed() -> None:
    values = np.array([1.5, 2.5], dtype=np.float64)
    assert evaluate_expression("float32(b1)", {"b1": values}).dtype == np.float32
    assert evaluate_expression("float64(b1)", {"b1": values}).dtype == np.float64
    cast = evaluate_expression("(b1 > 0).astype(float32)", {"b1": values})
    assert cast.dtype == np.float32
    assert cast.tolist() == [1.0, 1.0]


def _recompute_spec(nan_equal: bool = True, tolerance: float = 1e-6) -> dict[str, Any]:
    return {
        "name": "clip-check",
        "inputs": {"b1": "actual.dat"},
        "expr": "clip(b1, 0, 1)",
        "cast_float32": True,
        "compare_to": "expected.dat",
        "nan_equal": nan_equal,
        "expect": {
            "max_abs_diff": 0.0,
            "value_counts": [{"value": 0.8, "count": 1}, {"value": "nan", "count": 1}],
            "min": 0.0,
            "max": 1.0,
            "mean": 0.6,
            "mismatch": 0,
        },
        "tolerance": tolerance,
    }


def test_recompute_nan_counts_and_tolerance(
    tmp_path: Path, envi_factory: Callable[[str, NDArray[Any], str, int], Path]
) -> None:
    actual = np.array([[[0.8], [np.nan]], [[1.0], [0.0]]])
    envi_factory("actual", actual, "bip", 5)
    envi_factory("expected", actual, "bip", 4)
    passing = run_recompute(_recompute_spec(), tmp_path)
    assert passing["status"] == "PASS"
    assert passing["metrics"]["nan_count"] == 1
    assert passing["metrics"]["value_counts"][0]["count"] == 1
    failing = run_recompute(_recompute_spec(nan_equal=False), tmp_path)
    assert failing["status"] == "FAIL"
    assert failing["metrics"]["non_finite_mismatch"] == 1


def test_recompute_detects_value_count_failure(
    tmp_path: Path, envi_factory: Callable[[str, NDArray[Any], str, int], Path]
) -> None:
    actual = np.array([[[0.8], [0.0]], [[1.0], [0.0]]])
    envi_factory("actual", actual, "bsq", 4)
    envi_factory("expected", actual, "bsq", 4)
    spec = _recompute_spec()
    spec["expect"]["value_counts"] = [{"value": 0.8, "count": 2}]
    spec["expect"].pop("mean")
    assert run_recompute(spec, tmp_path)["status"] == "FAIL"


def test_verdict_transitions_and_file_absence(
    tmp_path: Path, registry: dict[str, Any]
) -> None:
    recipe = registry["recipes"][0]
    recipe["status"] = "VERIFIED_PARTIAL"
    recipe["verification"] = {
        "recompute": [],
        "files_must_exist": ["present*.dat"],
        "files_must_be_absent": [{"glob": "missing*.hdf", "reason": "原始数据缺口"}],
    }
    (tmp_path / "present-1.dat").write_bytes(b"ok")
    report = verify_recipe(recipe, tmp_path, registry)
    assert report["verdict"] == "PARTIAL"
    assert report["unresolved"] == ["原始数据缺口"]
    assert report["data_checked"] is True
    assert report["verification_scope"] == "full"
    (tmp_path / "missing-1.hdf").write_bytes(b"unexpected")
    failed = verify_recipe(recipe, tmp_path, registry)
    assert failed["verdict"] == "FAIL"
    assert failed["unresolved"] == []
    skipped = verify_recipe(recipe, tmp_path, registry, skip_data=True)
    assert skipped["verdict"] == "PARTIAL"
    assert skipped["mode"] == "no_data"
    assert skipped["verification_scope"] == "source_only"
    assert skipped["data_checked"] is False
    assert skipped["data_verdict"] == "NOT_RUN"


def test_source_corruption_fails_even_without_data(
    tmp_path: Path, registry: dict[str, Any]
) -> None:
    source = Path(registry["source_documents"][0]["path"])
    source.write_text("changed", encoding="utf-8")
    report = verify_recipe(registry["recipes"][0], tmp_path, registry, skip_data=True)
    assert report["verdict"] == "FAIL"
    assert report["checks"][0]["name"] == "source:S99"
