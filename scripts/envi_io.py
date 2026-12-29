"""ENVI header parsing and safe numpy readers for ENVI and TIFF rasters."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np

if TYPE_CHECKING:
    from numpy.typing import NDArray

try:
    import rasterio
except ImportError:  # pragma: no cover - depends on the host environment
    rasterio = None

_DTYPE_CODES = {1: "u1", 2: "i2", 3: "i4", 4: "f4", 5: "f8", 12: "u2"}
_INTEGER_KEYS = {
    "samples",
    "lines",
    "bands",
    "data type",
    "byte order",
    "header offset",
    "default bands",
}


def _header_value(key: str, raw: str) -> object:
    value = raw.strip()
    if value.startswith("{") and value.endswith("}"):
        value = value[1:-1].strip()
    if key == "band names":
        row = next(csv.reader([value], skipinitialspace=True), [])
        return [item.strip().strip("\"'") for item in row]
    if key in _INTEGER_KEYS:
        try:
            return int(value)
        except ValueError:
            return [int(item.strip()) for item in value.split(",")]
    return value


def _decode_header(raw: bytes) -> str:
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", errors="replace")


def parse_envi_header(path: str | Path) -> dict[str, Any]:
    """Parse an ENVI .hdr file, including multi-line braced values."""
    header_path = Path(path)
    lines = _decode_header(header_path.read_bytes()).splitlines()
    result: dict[str, Any] = {}
    pending_key = ""
    pending_parts: list[str] = []

    def store(key: str, raw: str) -> None:
        result[key] = _header_value(key, raw)

    for raw_line in lines:
        line = raw_line.strip()
        if not line or line.startswith(";") or line.upper() == "ENVI":
            continue
        if pending_key:
            pending_parts.append(line)
            if "}" in line:
                store(pending_key, " ".join(pending_parts))
                pending_key = ""
                pending_parts = []
            continue
        key, separator, value = line.partition("=")
        if not separator:
            continue
        key = key.strip().lower()
        value = value.strip()
        if "{" in value and "}" not in value:
            pending_key = key
            pending_parts = [value]
        else:
            store(key, value)
    if pending_key:
        msg = f"unterminated braced value for {pending_key}: {header_path}"
        raise ValueError(msg)
    return result


_ENVI_DATA_SUFFIXES = {".dat", ".img", ".bil", ".bip", ".bsq", ".sli", ".envi"}


def _envi_paths(path: Path) -> tuple[Path, Path]:
    if path.suffix.lower() != ".hdr":
        append = [
            path.with_name(path.name + ".hdr"),
            path.with_name(path.name + ".HDR"),
        ]
        replace = [path.with_suffix(".hdr"), path.with_suffix(".HDR")]
        candidates = (
            replace + append
            if path.suffix.lower() in _ENVI_DATA_SUFFIXES
            else append + replace
        )
        header_path = next((c for c in candidates if c.is_file()), candidates[0])
        return path, header_path
    candidates = [path.with_suffix(""), path.with_suffix(".dat")]
    data_path = next(
        (candidate for candidate in candidates if candidate.is_file()), candidates[0]
    )
    return data_path, path


def _positive_int(header: dict[str, Any], key: str) -> int:
    value = header.get(key)
    if not isinstance(value, int) or value <= 0:
        msg = f"ENVI header requires positive integer {key}"
        raise ValueError(msg)
    return value


def read_envi(
    path: str | Path, band: int | None = None
) -> tuple[NDArray[Any], dict[str, Any]]:
    """Read BSQ/BIL/BIP data into (lines, samples, bands), or a selected band."""
    data_path, header_path = _envi_paths(Path(path))
    header = parse_envi_header(header_path)
    lines = _positive_int(header, "lines")
    samples = _positive_int(header, "samples")
    bands = _positive_int(header, "bands")
    code = header.get("data type")
    if code not in _DTYPE_CODES:
        msg = f"unsupported ENVI data type code: {code}"
        raise ValueError(msg)
    byte_order = ">" if header.get("byte order", 0) == 1 else "<"
    dtype = np.dtype(f"{byte_order}{_DTYPE_CODES[code]}")
    interleave = str(header.get("interleave", "")).lower()
    if interleave not in {"bsq", "bil", "bip"}:
        msg = f"unsupported ENVI interleave: {interleave}"
        raise ValueError(msg)
    offset = header.get("header offset", 0)
    if not isinstance(offset, int) or offset < 0:
        msg = "header offset must be a non-negative integer"
        raise ValueError(msg)
    count = lines * samples * bands
    flat = np.fromfile(data_path, dtype=dtype, count=count, offset=offset)
    if flat.size != count:
        msg = f"ENVI data too short: expected {count} values, got {flat.size}"
        raise ValueError(msg)
    if interleave == "bsq":
        array = flat.reshape((bands, lines, samples)).transpose(1, 2, 0)
    elif interleave == "bil":
        array = flat.reshape((lines, bands, samples)).transpose(0, 2, 1)
    else:
        array = flat.reshape((lines, samples, bands))
    if band is not None:
        if not 1 <= band <= bands:
            msg = f"band must be in 1..{bands}, got {band}"
            raise ValueError(msg)
        return np.ascontiguousarray(array[:, :, band - 1]), header
    return np.ascontiguousarray(array), header


def _read_tiff(path: Path, band: int | None) -> tuple[NDArray[Any], dict[str, Any]]:
    if rasterio is None:
        msg = "rasterio is required to read TIFF images"
        raise RuntimeError(msg)
    with rasterio.open(path) as source:
        if band is not None and not 1 <= band <= source.count:
            msg = f"band must be in 1..{source.count}, got {band}"
            raise ValueError(msg)
        data = source.read(band) if band is not None else source.read()
        if band is None:
            data = data.transpose(1, 2, 0)
        header: dict[str, Any] = {
            "driver": source.driver,
            "samples": source.width,
            "lines": source.height,
            "bands": source.count,
            "data type": np.dtype(source.dtypes[0]).str,
            "crs": str(source.crs) if source.crs else None,
            "transform": tuple(source.transform),
        }
    return np.ascontiguousarray(data), header


def read_image(
    path: str | Path, band: int | None = None
) -> tuple[NDArray[Any], dict[str, Any]]:
    """Dispatch TIFF reads to rasterio and every other raster to ENVI."""
    image_path = Path(path)
    if image_path.suffix.lower() in {".tif", ".tiff"}:
        return _read_tiff(image_path, band)
    return read_envi(image_path, band)


def read_raster_spec(
    spec: object, data_root: Path
) -> tuple[NDArray[Any], dict[str, Any]]:
    """Read a path or {path, band} input specification relative to data_root."""
    if isinstance(spec, str):
        relative, band = spec, None
    elif isinstance(spec, dict) and isinstance(spec.get("path"), str):
        relative = spec["path"]
        band = spec.get("band")
        if band is not None and (not isinstance(band, int) or band < 1):
            msg = f"invalid input specification: {spec!r}"
            raise ValueError(msg)
    else:
        msg = f"invalid input specification: {spec!r}"
        raise TypeError(msg)
    return read_image(data_root / relative, band=band)


def sha256_file(path: str | Path) -> str:
    """Compute a file's SHA-256 in bounded chunks."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
