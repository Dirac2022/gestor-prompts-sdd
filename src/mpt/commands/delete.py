"""`mpt delete` — remove a prompt with confirmation."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from mpt import db
from mpt.commands._common import open_conn
from mpt.errors import UsageError
from mpt.output import json_line

if TYPE_CHECKING:
    import argparse

_AFFIRMATIVE = {"y", "s", "yes", "sí", "si"}


def add_args(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "delete",
        help="Elimina un prompt (con confirmación).",
        description="Borra un prompt por id tras confirmación interactiva.",
    )
    parser.add_argument("id", help="Identificador numérico del prompt.")
    parser.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="Salta la confirmación interactiva.",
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


def _confirm(prompt_id: int, title: str) -> bool:
    sys.stderr.write(f"Borrar prompt #{prompt_id} '{title}'? [y/N]: ")
    sys.stderr.flush()
    answer = sys.stdin.readline().strip().lower()
    return answer in _AFFIRMATIVE


def run(args: argparse.Namespace) -> int:
    prompt_id = _parse_id(args.id)
    with open_conn(args) as conn:
        prompt = db.fetch_prompt(conn, prompt_id)
        confirmed = True if args.yes else _confirm(prompt.id, prompt.title)
        if not confirmed:
            if args.json:
                print(json_line({"id": prompt.id, "deleted": False, "reason": "cancelled"}))
            else:
                print("Cancelado")
            return 0
        db.delete_prompt(conn, prompt.id)

    if args.json:
        print(json_line({"id": prompt_id, "deleted": True}))
    else:
        print(f"prompt #{prompt_id} borrado")
    return 0
