"""Safe expression evaluation and evidence checks for ENVI recipes."""

from __future__ import annotations

import math
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np

from envi_expr import SafeExpressionError, evaluate_expression
from envi_io import read_raster_spec, sha256_file

if TYPE_CHECKING:
    from numpy.typing import NDArray

__all__ = [
    "SafeExpressionError",
    "evaluate_expression",
    "run_recompute",
    "verify_recipe",
]


def _count_value(array: NDArray[Any], value: object) -> int:
    if (
        value is None
        or value == "nan"
        or (isinstance(value, float) and math.isnan(value))
    ):
        return int(np.count_nonzero(np.isnan(array)))
    return int(np.count_nonzero(array == value))


def _metrics(
    actual: NDArray[Any], expected: NDArray[Any], nan_equal: bool, values: list[object]
) -> dict[str, Any]:
    if actual.shape != expected.shape:
        msg = f"shape mismatch: computed {actual.shape}, compare_to {expected.shape}"
        raise ValueError(msg)
    finite = np.isfinite(actual)
    both_finite = finite & np.isfinite(expected)
    unequal = np.asarray(actual != expected)
    if nan_equal:
        unequal &= ~(np.isnan(actual) & np.isnan(expected))
    non_finite_mismatch = int(np.count_nonzero(unequal & ~both_finite))
    differences = np.abs(actual[both_finite] - expected[both_finite])
    scalar_values = actual[finite]
    return {
        "max_abs_diff": float(differences.max()) if differences.size else 0.0,
        "mismatch_count": int(np.count_nonzero(unequal)),
        "non_finite_mismatch": non_finite_mismatch,
        "nan_count": int(np.count_nonzero(np.isnan(actual))),
        "finite_count": int(finite.sum()),
        "min": float(scalar_values.min()) if scalar_values.size else None,
        "max": float(scalar_values.max()) if scalar_values.size else None,
        "mean": float(np.mean(scalar_values, dtype=np.float64))
        if scalar_values.size
        else None,
        "value_counts": [
            {"value": value, "count": _count_value(actual, value)} for value in values
        ],
    }


def _expectation_errors(
    expect: dict[str, Any], metrics: dict[str, Any], tolerance: float
) -> list[str]:
    errors: list[str] = []
    if metrics["non_finite_mismatch"]:
        errors.append(f"non-finite mismatches: {metrics['non_finite_mismatch']}")
    for key, wanted in expect.items():
        if key == "value_counts":
            for wanted_item, actual_item in zip(
                wanted, metrics["value_counts"], strict=True
            ):
                if wanted_item["count"] != actual_item["count"]:
                    errors.append(
                        f"value_counts mismatch: {wanted_item} != {actual_item}"
                    )
            continue
        actual = metrics.get("mismatch_count" if key == "mismatch" else key)
        if actual is None or not isinstance(wanted, int | float):
            errors.append(f"unsupported or unavailable expectation: {key}={wanted!r}")
        elif key.endswith("count") or key == "mismatch":
            if actual != wanted:
                errors.append(f"{key}: expected {wanted}, got {actual}")
        elif not math.isclose(
            float(actual), float(wanted), rel_tol=0.0, abs_tol=tolerance
        ):
            errors.append(f"{key}: expected {wanted} ±{tolerance}, got {actual}")
    return errors


_SQUEEZABLE_NDIM = 3


def _squeeze_single_band(array: NDArray[Any]) -> NDArray[Any]:
    if array.ndim == _SQUEEZABLE_NDIM and array.shape[-1] == 1:
        return array[..., 0]
    return array


def run_recompute(spec: dict[str, Any], data_root: Path) -> dict[str, Any]:
    """Run one numerical recomputation and compare it with its evidence raster."""
    inputs = {
        name: _squeeze_single_band(read_raster_spec(raw_spec, data_root)[0])
        for name, raw_spec in spec["inputs"].items()
    }
    actual = _squeeze_single_band(evaluate_expression(spec["expr"], inputs))
    if spec.get("cast_float32"):
        actual = actual.astype(np.float32)
    expected = _squeeze_single_band(read_raster_spec(spec["compare_to"], data_root)[0])
    expect = spec.get("expect", {})
    values = [item["value"] for item in expect.get("value_counts", [])]
    metrics = _metrics(actual, expected, spec.get("nan_equal", True), values)
    errors = _expectation_errors(expect, metrics, float(spec.get("tolerance", 1e-6)))
    return {
        "name": spec.get("name", spec["expr"]),
        "status": "FAIL" if errors else "PASS",
        "detail": "; ".join(errors) if errors else "recompute matches expectations",
        "metrics": metrics,
    }


def _check(name: str, passed: bool, detail: str) -> dict[str, Any]:
    return {
        "name": name,
        "status": "PASS" if passed else "FAIL",
        "detail": detail,
        "metrics": {},
    }


def _matches(data_root: Path, pattern: str) -> list[str]:
    if not any(marker in pattern for marker in "*?["):
        candidate = data_root / pattern
        return [str(candidate)] if candidate.exists() else []
    return sorted(str(path) for path in data_root.glob(pattern))


def _source_checks(
    recipe: dict[str, Any], registry: dict[str, Any]
) -> list[dict[str, Any]]:
    sources = {source["id"]: source for source in registry["source_documents"]}
    checks = []
    for source_id in recipe["source_documents"]:
        source = sources.get(source_id)
        if source is None:
            checks.append(
                _check(f"source:{source_id}", passed=False, detail="source id missing")
            )
            continue
        path = Path(source["path"])
        actual = sha256_file(path) if path.is_file() else "missing"
        passed = actual == source["sha256"].lower()
        checks.append(_check(f"source:{source_id}", passed, f"sha256={actual}"))
    return checks


def verify_recipe(
    recipe: dict[str, Any],
    data_root: Path,
    registry: dict[str, Any],
    skip_data: bool = False,
) -> dict[str, Any]:
    """Verify source hashes and, unless skipped, files and numerical evidence."""
    checks = _source_checks(recipe, registry)
    unresolved: list[str] = []
    recompute_total = 0
    if not skip_data:
        verification = recipe["verification"]
        for pattern in verification.get("files_must_exist", []):
            matches = _matches(data_root, pattern)
            checks.append(
                _check(f"exists:{pattern}", bool(matches), f"matches={len(matches)}")
            )
        for item in verification.get("files_must_be_absent", []):
            pattern = item["glob"] if isinstance(item, dict) else str(item)
            matches = _matches(data_root, pattern)
            absent_ok = not matches
            checks.append(
                _check(f"absent:{pattern}", absent_ok, f"matches={len(matches)}")
            )
            if absent_ok and isinstance(item, dict) and item.get("reason"):
                unresolved.append(item["reason"])
        for spec in verification.get("recompute", []):
            recompute_total += 1
            try:
                checks.append(run_recompute(spec, data_root))
            except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
                checks.append(
                    _check(spec.get("name", "recompute"), passed=False, detail=str(exc))
                )
    passed = all(check["status"] == "PASS" for check in checks)
    verdict = (
        "FAIL"
        if not passed
        else "PARTIAL"
        if recipe["status"] == "VERIFIED_PARTIAL"
        else "PASS"
    )
    return {
        "id": recipe["id"],
        "verdict": verdict,
        "mode": "no_data" if skip_data else "data",
        "verification_scope": "source_only" if skip_data else "full",
        "data_checked": not skip_data,
        "data_verdict": "NOT_RUN" if skip_data else verdict,
        "recompute_count": recompute_total,
        "checks": checks,
        "unresolved": unresolved,
    }
