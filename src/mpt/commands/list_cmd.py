"""`mpt list` — show all prompts, optionally filtered by tag."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mpt import db
from mpt.commands._common import open_conn
from mpt.output import format_iso, json_line, render_list_human

if TYPE_CHECKING:
    import argparse


def add_args(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "list",
        help="Lista los prompts guardados.",
        description="Muestra todos los prompts (o filtrados por tag).",
    )
    parser.add_argument("--tag", help="Solo prompts que contengan este tag.")
    parser.add_argument("--json", action="store_true", help="Salida en JSON.")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace) -> int:
    with open_conn(args) as conn:
        prompts = db.list_prompts(conn, tag=args.tag)

    if args.json:
        payload = {
            "prompts": [
                {
                    "id": p.id,
                    "title": p.title,
                    "tags": list(p.tags),
                    "created_at": format_iso(p.created_at),
                }
                for p in prompts
            ]
        }
        print(json_line(payload))
        return 0

    if not prompts:
        print("No hay prompts guardados")
        return 0
    print(render_list_human(prompts))
    return 0
