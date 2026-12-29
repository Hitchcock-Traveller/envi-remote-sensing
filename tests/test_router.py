from __future__ import annotations

from typing import Any

import pytest

from envi_registry import route


def registry_with_aliases(aliases: list[list[str]]) -> dict[str, Any]:
    return {
        "recipes": [
            {"id": f"R{index}", "title": f"Recipe {index}", "aliases": values}
            for index, values in enumerate(aliases)
        ]
    }


def test_ranking_and_case_insensitive_distinct_aliases() -> None:
    registry = registry_with_aliases([["NDVI", "ndvi", "异常值"], ["NDVI"]])
    matches = route(registry, "ndvi 异常值")
    assert [(score, item["id"]) for score, item in matches] == [(7, "R0"), (4, "R1")]


def test_tie_break_preserves_recipe_order() -> None:
    registry = registry_with_aliases([["NDVI"], ["ndvi"], ["水体"]])
    matches = route(registry, "NDVI")
    assert [item["id"] for _, item in matches] == ["R0", "R1"]
    assert all(score == 4 for score, _ in matches)


def test_no_match_and_top_limit() -> None:
    registry = registry_with_aliases([["NDVI"], ["RSEI"], ["CEM"]])
    assert route(registry, "决策树") == []
    assert len(route(registry, "NDVI RSEI CEM", top=2)) == 2


@pytest.mark.parametrize(
    ("aliases", "task", "expected"),
    [
        (["太湖", "叶绿素a"], "太湖 叶绿素a 反演", "R0"),
        (["RSEI", "遥感生态指数"], "计算 RSEI 遥感生态指数", "R0"),
        (["决策树分类"], "决策树分类", "R0"),
        (["QuickBird", "阴影检测"], "QuickBird 阴影检测", "R0"),
    ],
)
def test_distinct_keyword_routing(aliases: list[str], task: str, expected: str) -> None:
    assert route(registry_with_aliases([aliases]), task)[0][1]["id"] == expected
