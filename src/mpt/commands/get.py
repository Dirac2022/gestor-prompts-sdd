"""`mpt get` — print a prompt and copy it to the clipboard."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from mpt import clipboard, db
from mpt.commands._common import open_conn
from mpt.errors import UsageError
from mpt.output import format_iso, json_line

if TYPE_CHECKING:
    import argparse


def add_args(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "get",
        help="Imprime un prompt y lo copia al portapapeles.",
        description="Recupera un prompt por id, lo imprime en stdout y lo copia.",
    )
    parser.add_argument("id", help="Identificador numérico del prompt.")
    parser.add_argument(
        "--no-copy",
        action="store_true",
        help="No intentar copiar al portapapeles.",
    )
    parser.add_argument("--json", action="store_true", help="Salida en JSON.")
    parser.set_defaults(handler=run)


def _parse_id(raw: str) -> int:
    try:
        value = int(raw)
    except ValueError as exc:
        raise UsageError(f"id inválido: {raw!r}; debe ser un entero positivo") from exc
    if value <= 0:
        raise UsageError(f"id inválido: {raw!r}; debe ser un entero positivo")
    return value


def run(args: argparse.Namespace) -> int:
    prompt_id = _parse_id(args.id)
    with open_conn(args) as conn:
        prompt = db.fetch_prompt(conn, prompt_id)

    status = clipboard.ClipboardStatus.SKIPPED if args.no_copy else clipboard.copy(prompt.content)

    if args.json:
        payload = {
            "id": prompt.id,
            "title": prompt.title,
            "content": prompt.content,
            "tags": list(prompt.tags),
            "created_at": format_iso(prompt.created_at),
            "clipboard": status.value,
        }
        print(json_line(payload))
    else:
        sys.stdout.write(prompt.content)
        if not prompt.content.endswith("\n"):
            sys.stdout.write("\n")
        if status is clipboard.ClipboardStatus.UNAVAILABLE:
            print(
                "advertencia: portapapeles no disponible; "
                "instala xclip/wl-copy/pbcopy si lo necesitas",
                file=sys.stderr,
            )
    return 0
