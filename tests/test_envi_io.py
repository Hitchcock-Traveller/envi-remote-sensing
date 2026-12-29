from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np
import pytest
from affine import Affine

from envi_io import parse_envi_header, read_envi, read_image, sha256_file

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from numpy.typing import NDArray


@pytest.mark.parametrize("interleave", ["bsq", "bil", "bip"])
@pytest.mark.parametrize("code", [1, 2, 3, 4, 5, 12])
def test_envi_roundtrip_all_types_and_interleaves(
    envi_factory: Callable[[str, NDArray[Any], str, int], Path],
    interleave: str,
    code: int,
) -> None:
    expected = np.arange(24).reshape(2, 3, 4)
    path = envi_factory(f"image-{code}-{interleave}", expected, interleave, code)
    actual, header = read_envi(path)
    assert np.array_equal(actual, expected)
    assert header["interleave"] == interleave
    assert header["data type"] == code
    assert header["band names"] == ["red", "green", "blue", "nir"]
    assert np.array_equal(read_envi(path, band=2)[0], expected[:, :, 1])


def test_header_multiline_and_hash(tmp_path: Path) -> None:
    data = tmp_path / "small.dat"
    data.write_bytes(b"abc")
    data.with_suffix(".hdr").write_text(
        "ENVI\n; comment\ndescription = {first\n second}\n"
        "band names = {\n 'a', \"b\"\n}\n",
        encoding="utf-8",
    )
    header = parse_envi_header(data.with_suffix(".hdr"))
    assert header["description"] == "first second"
    assert header["band names"] == ["a", "b"]
    assert (
        sha256_file(data)
        == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )


def test_band_and_shape_errors(
    envi_factory: Callable[[str, NDArray[Any], str, int], Path],
) -> None:
    path = envi_factory("small", np.zeros((1, 2, 1)), "bsq", 1)
    with pytest.raises(ValueError, match="band must be"):
        read_envi(path, band=2)


def test_tiff_read_when_rasterio_available(tmp_path: Path) -> None:
    rasterio = pytest.importorskip("rasterio")
    path = tmp_path / "image.tif"
    expected = np.arange(12, dtype=np.uint16).reshape(2, 2, 3)
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        width=2,
        height=2,
        count=3,
        dtype="uint16",
        transform=Affine(2, 0, 100, 0, -2, 200),
    ) as target:
        target.write(expected.transpose(2, 0, 1))
    actual, header = read_image(path)
    assert np.array_equal(actual, expected)
    assert header["bands"] == 3
    assert np.array_equal(read_image(path, band=3)[0], expected[:, :, 2])


def test_dotted_extensionless_name_prefers_appended_header(tmp_path: Path) -> None:
    data = tmp_path / "scene.1999.11"
    data.write_bytes(bytes(range(4)))
    (tmp_path / "scene.1999.11.HDR").write_text(
        "ENVI\nsamples = 2\nlines = 2\nbands = 1\ndata type = 1\ninterleave = bsq\n",
        encoding="utf-8",
    )
    actual, header = read_envi(data)
    assert actual.shape == (2, 2, 1)
    assert header["samples"] == 2
