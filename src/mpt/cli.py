"""Top-level CLI entry point: argparse parser + main()."""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING

from mpt import __version__
from mpt.errors import MptError, exit_code_for

if TYPE_CHECKING:
    from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mpt",
        description="Gestor de prompts personales con almacenamiento SQLite local.",
    )
    parser.add_argument("--version", action="version", version=f"mpt {__version__}")
    parser.add_argument(
        "--db",
        dest="db_path",
        default=None,
        help="ruta a prompts.db (override de MPT_DB_PATH / XDG_CONFIG_HOME).",
    )
    subparsers = parser.add_subparsers(dest="command", metavar="COMMAND")

    # Subcommands register themselves below. Imports are local to keep
    # CLI startup snappy when --help is the only thing requested.
    from mpt.commands import add as add_cmd
    from mpt.commands import delete as delete_cmd
    from mpt.commands import get as get_cmd
    from mpt.commands import list_cmd
    from mpt.commands import search as search_cmd

    add_cmd.add_args(subparsers)
    list_cmd.add_args(subparsers)
    search_cmd.add_args(subparsers)
    get_cmd.add_args(subparsers)
    delete_cmd.add_args(subparsers)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 1
    try:
        handler = args.handler
        return int(handler(args))
    except MptError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return exit_code_for(exc)
    except KeyboardInterrupt:
        print("\nCancelado", file=sys.stderr)
        return 1


def main_entry() -> None:
    sys.exit(main())
