"""Command-line interface for the ENVI recipe registry and verifier."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from envi_registry import RegistryError, get_recipe, load_registry, render_plan, route
from envi_verify import verify_recipe

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

DEFAULT_REGISTRY = (
    Path(__file__).resolve().parents[1] / "references" / "envi-recipes.v1.json"
)


def _json_text(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")


def _cmd_validate(args: argparse.Namespace) -> int:
    try:
        registry = load_registry(args.registry, check_hashes=True)
    except RegistryError as exc:
        print(f"REGISTRY_ERROR\n{exc}", file=sys.stderr)
        return 1
    recipe_count = len(registry["recipes"])
    source_count = len(registry["source_documents"])
    print(f"REGISTRY_OK recipes={recipe_count} sources={source_count}")
    return 0


def _cmd_list(args: argparse.Namespace) -> int:
    registry = load_registry(args.registry)
    rows = [
        {"id": item["id"], "status": item["status"], "title": item["title"]}
        for item in registry["recipes"]
    ]
    if args.json:
        print(_json_text(rows))
    else:
        for row in rows:
            print(f"{row['id']}\t{row['status']}\t{row['title']}")
    return 0


def _cmd_show(args: argparse.Namespace) -> int:
    recipe = get_recipe(load_registry(args.registry), args.id)
    if args.json:
        print(_json_text(recipe))
    else:
        print(f"{recipe['id']}\t{recipe['status']}\t{recipe['title']}")
        print(recipe["summary"])
        print(f"reference: {recipe['reference']}")
        print(f"aliases: {'、'.join(recipe['aliases'])}")
    return 0


def _cmd_route(args: argparse.Namespace) -> int:
    if args.top < 1:
        msg = "--top must be a positive integer"
        raise RegistryError(msg)
    matches = route(load_registry(args.registry), args.task, args.top)
    if not matches:
        print("NO_MATCH")
        return 1
    rows = [
        {"rank": rank, "id": recipe["id"], "score": score, "title": recipe["title"]}
        for rank, (score, recipe) in enumerate(matches, start=1)
    ]
    if args.json:
        print(_json_text(rows))
    else:
        for row in rows:
            print(f"{row['rank']}\t{row['id']}\tscore={row['score']}\t{row['title']}")
    return 0


def _cmd_plan(args: argparse.Namespace) -> int:
    recipe = get_recipe(load_registry(args.registry), args.id)
    markdown = render_plan(recipe)
    if args.out:
        _write(args.out, markdown)
        print(f"PLAN_WRITTEN {args.out}")
    else:
        print(markdown)
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    registry = load_registry(args.registry)
    recipe = get_recipe(registry, args.id)
    data_root = args.data_root or Path(registry["data_root"])
    report = verify_recipe(recipe, data_root, registry, skip_data=args.no_data)
    if args.out:
        _write(args.out, _json_text(report))
    if args.json:
        print(_json_text(report))
    else:
        print(
            f"{report['id']} {report['verdict']} "
            f"scope={report['verification_scope']} "
            f"data_checked={report['data_checked']}"
        )
        for check in report["checks"]:
            print(f"{check['status']}\t{check['name']}\t{check['detail']}")
        for item in report["unresolved"]:
            print(f"UNRESOLVED\t{item}")
    return 1 if report["verdict"] == "FAIL" else 0


def _registry_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser("validate", allow_abbrev=False)
    _registry_argument(validate)
    validate.set_defaults(handler=_cmd_validate)

    list_parser = subparsers.add_parser("list", allow_abbrev=False)
    _registry_argument(list_parser)
    list_parser.add_argument("--json", action="store_true")
    list_parser.set_defaults(handler=_cmd_list)

    show = subparsers.add_parser("show", allow_abbrev=False)
    _registry_argument(show)
    show.add_argument("--id", required=True)
    show.add_argument("--json", action="store_true")
    show.set_defaults(handler=_cmd_show)

    route_parser = subparsers.add_parser("route", allow_abbrev=False)
    _registry_argument(route_parser)
    route_parser.add_argument("--task", required=True)
    route_parser.add_argument("--top", type=int, default=3)
    route_parser.add_argument("--json", action="store_true")
    route_parser.set_defaults(handler=_cmd_route)

    plan = subparsers.add_parser("plan", allow_abbrev=False)
    _registry_argument(plan)
    plan.add_argument("--id", required=True)
    plan.add_argument("--out", type=Path)
    plan.set_defaults(handler=_cmd_plan)

    verify = subparsers.add_parser("verify", allow_abbrev=False)
    _registry_argument(verify)
    verify.add_argument("--id", required=True)
    verify.add_argument("--json", action="store_true")
    verify.add_argument("--out", type=Path)
    verify.add_argument("--no-data", action="store_true")
    verify.add_argument("--data-root", type=Path)
    verify.set_defaults(handler=_cmd_verify)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI.

    Exit codes: 0 = success / verify PASS or PARTIAL; 1 = verify FAIL, route
    NO_MATCH, or `validate` registry error; 2 = input/usage or runtime error.
    """
    args = _parser().parse_args(argv)
    handler: Callable[[argparse.Namespace], int] = args.handler
    try:
        return handler(args)
    except (RegistryError, OSError, ValueError, MemoryError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
