"""`mpt search` — case-insensitive substring search across title+content."""

from __future__ import annotations

from typing import TYPE_CHECKING

from mpt import db
from mpt.commands._common import open_conn
from mpt.output import json_line, make_snippet, render_search_human

if TYPE_CHECKING:
    import argparse


def add_args(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "search",
        help="Busca prompts por texto en título o contenido.",
        description="Búsqueda insensible a mayúsculas.",
    )
    parser.add_argument("text", help="Texto a buscar (subcadena).")
    parser.add_argument("--json", action="store_true", help="Salida en JSON.")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace) -> int:
    with open_conn(args) as conn:
        prompts = db.search_prompts(conn, args.text)

    results = [(p, make_snippet(p.content, args.text)) for p in prompts]

    if args.json:
        payload = {
            "results": [
                {"id": p.id, "title": p.title, "snippet": snippet} for p, snippet in results
            ]
        }
        print(json_line(payload))
        return 0

    if not results:
        print("Sin resultados")
        return 0
    print(render_search_human(results))
    return 0
