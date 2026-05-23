"""`mpt add` — create a new prompt."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from mpt import db
from mpt.commands._common import open_conn
from mpt.errors import DataError
from mpt.models import normalize_tags, parse_tags_arg, validate_content, validate_title
from mpt.output import format_iso, json_line

if TYPE_CHECKING:
    import argparse


def add_args(subparsers: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    parser = subparsers.add_parser(
        "add",
        help="Añade un nuevo prompt.",
        description="Crea un prompt nuevo y devuelve su id.",
    )
    parser.add_argument("--title", help="Título (una línea, no vacío).")
    parser.add_argument("--content", help="Contenido del prompt (no vacío).")
    parser.add_argument(
        "--tags",
        help="Tags separados por comas, p. ej. 'email,formal'.",
    )
    parser.add_argument("--json", action="store_true", help="Salida en JSON.")
    parser.set_defaults(handler=run)


def _prompt_user(label: str, multiline: bool = False) -> str:
    if multiline:
        sys.stderr.write(f"{label} (termina con Ctrl-D):\n")
        sys.stderr.flush()
        return sys.stdin.read()
    sys.stderr.write(f"{label}: ")
    sys.stderr.flush()
    line = sys.stdin.readline()
    if not line:
        return ""
    return line.rstrip("\n")


def run(args: argparse.Namespace) -> int:
    title_raw = args.title if args.title is not None else _prompt_user("Título")
    content_raw = (
        args.content if args.content is not None else _prompt_user("Contenido", multiline=True)
    )

    title = validate_title(title_raw)
    content = validate_content(content_raw)

    if args.tags is not None:
        tags = parse_tags_arg(args.tags)
    elif args.title is None and args.content is None:
        # interactive mode — also ask for tags
        raw = _prompt_user("Tags (coma-separados, vacío = ninguno)")
        tags = parse_tags_arg(raw) if raw else ()
    else:
        tags = ()

    now = datetime.now(UTC)
    with open_conn(args) as conn:
        try:
            prompt_id = db.insert_prompt(conn, title, content, tags, now)
        except Exception as exc:  # noqa: BLE001
            raise DataError(f"no se pudo guardar el prompt: {exc}") from exc

    if args.json:
        print(json_line({"id": prompt_id, "created_at": format_iso(now)}))
    else:
        print(f"prompt #{prompt_id} guardado")
    return 0


# Re-export so `normalize_tags` is available for direct callers / tests.
__all__ = ["add_args", "run", "normalize_tags"]
