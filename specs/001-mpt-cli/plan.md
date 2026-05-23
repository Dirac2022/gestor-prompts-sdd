# Implementation Plan: CLI `mpt` para Gestión de Prompts Personales

**Branch**: `001-mpt-cli` | **Date**: 2026-05-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-mpt-cli/spec.md`

## Summary

`mpt` es un CLI Python 3.12+ que gestiona prompts personales en una base
SQLite local (`~/.config/mpt/prompts.db`). Expone cinco subcomandos —
`add`, `list`, `search`, `get`, `delete` — todos con `--help` y `--json`,
mensajes accionables, y degradación grácil cuando el portapapeles no está
disponible. El diseño favorece dependencias mínimas (stdlib + `pyperclip`)
y tipado estricto verificado por `mypy --strict`.

## Technical Context

**Language/Version**: Python 3.12+ (Principio I — tipado estricto exige
features de typing modernas como `type` statements y `Self`).

**Primary Dependencies**:
- Runtime: `pyperclip ~= 1.9` (única dep externa runtime — clipboard
  multiplataforma; sin alternativa razonable en stdlib).
- Stdlib: `argparse` (parsing), `sqlite3` (persistencia), `pathlib`,
  `dataclasses`, `os` (resolución `XDG_CONFIG_HOME`).
- Dev: `pytest ~= 8.3`, `pytest-cov ~= 5.0`, `mypy ~= 1.13`,
  `ruff ~= 0.7`, `pip-audit ~= 2.7`.

**Storage**: SQLite (vía stdlib `sqlite3`); archivo en
`~/.config/mpt/prompts.db` (respetando `XDG_CONFIG_HOME` si está
definido).

**Testing**: `pytest` con `pytest-cov`; cobertura mínima 80% (Principio
II); base de datos en archivo temporal (`tmp_path`) para tests, jamás se
mockea SQLite.

**Target Platform**: Linux, macOS, Windows. CI obligatorio en al menos
Linux + macOS.

**Project Type**: CLI single-project (Opción 1 del template).

**Performance Goals**:
- Búsqueda < 1 s sobre 10 000 prompts en SSD (SC-002).
- Comandos `add`/`get` < 100 ms en interacción interactiva típica.

**Constraints**:
- 100 % offline (Principio III; FR-004).
- Sin telemetría ni servicios externos.
- Códigos de salida unix-style (0/1/2/3) — FR-024.

**Scale/Scope**:
- Decenas a unos pocos miles de prompts por usuario.
- 5 subcomandos, 24 FRs, 4 user stories.
- LOC estimado: < 1 500 líneas de producción + tests.

## Constitution Check

*GATE: Debe pasar antes de Phase 0 research. Re-evaluar tras Phase 1.*

| Principio | Gate | Estado | Notas |
|-----------|------|--------|-------|
| I. Código Limpio + Tipado Estricto | Todo módulo nuevo pasa `mypy --strict` y `ruff` sin errores | ✅ PASS | Python 3.12 elegido; CI lo verifica. |
| II. Tests Obligatorios + Cobertura ≥ 80 % | Cada FR tiene al menos un test pytest; cobertura medida en CI | ✅ PASS | Plan de tasks reflejará tests por user story. |
| III. SQLite Local — Sin Cloud | Persistencia exclusivamente local, sin dependencias de red | ✅ PASS | `sqlite3` stdlib + archivo local. |
| IV. UX de CLI: Comandos Cortos y Claros | Nombre raíz ≤ 8 chars, verbos unívocos, `--help`/`--json`/exit codes consistentes | ✅ PASS | `mpt` (3 chars) + `add`/`list`/`search`/`get`/`delete`; contratos en `contracts/cli.md`. |
| V. Dependencias Maduras y Mantenidas | Cada dep ≥ 1.0, release < 12 meses, mantenimiento activo, licencia permisiva | ✅ PASS | Solo `pyperclip` runtime (1.9.x, MIT, mantenida); resto stdlib. Dev deps todas maduras. |

**Resultado**: sin violaciones; sin entradas en Complexity Tracking.

Re-evaluación post-diseño Phase 1: ✅ sin nuevas violaciones (ver
`research.md` — todas las decisiones técnicas confirman cumplimiento).

## Project Structure

### Documentation (this feature)

```text
specs/001-mpt-cli/
├── plan.md              # Este archivo (/speckit-plan)
├── research.md          # Phase 0 — decisiones técnicas
├── data-model.md        # Phase 1 — esquema SQLite y entidad Prompt
├── quickstart.md        # Phase 1 — instrucciones de arranque local
├── contracts/
│   └── cli.md           # Contrato de subcomandos: args, flags, JSON, exit codes
├── checklists/
│   └── requirements.md  # Quality gate del spec
└── tasks.md             # Phase 2 (creado por /speckit-tasks)
```

### Source Code (repository root)

```text
src/
└── mpt/
    ├── __init__.py
    ├── __main__.py          # `python -m mpt` entry point
    ├── cli.py               # argparse: parser raíz + subparsers
    ├── commands/
    │   ├── __init__.py
    │   ├── add.py
    │   ├── list_cmd.py      # nombre con `_cmd` para no colisionar con builtin
    │   ├── search.py
    │   ├── get.py
    │   └── delete.py
    ├── db.py                # apertura, migración, queries tipadas
    ├── models.py            # `Prompt` dataclass; tipos de retorno
    ├── clipboard.py         # wrapper pyperclip + detección de fallo
    ├── output.py            # formato humano vs --json
    ├── config.py            # resolución de ruta de DB (XDG)
    └── errors.py            # excepciones tipadas + mapeo a exit codes

tests/
├── unit/
│   ├── test_models.py
│   ├── test_db.py
│   ├── test_clipboard.py
│   ├── test_output.py
│   └── test_config.py
├── integration/
│   ├── test_add.py
│   ├── test_list.py
│   ├── test_search.py
│   ├── test_get.py
│   └── test_delete.py
└── conftest.py              # fixtures: tmp DB path, captured stdout/stderr

pyproject.toml               # build + deps + ruff + mypy config
README.md                    # uso e instalación
```

**Structure Decision**: single-project CLI (Opción 1 del template).
Toda la lógica vive bajo `src/mpt/`; los tests reflejan la estructura
con `unit/` para módulos puros y `integration/` para los flujos de cada
subcomando contra una DB temporal real (sin mocks, alineado con la
constitución sobre tests deterministas).

## Complexity Tracking

> Sin violaciones del Constitution Check; no aplica.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|--------------------------------------|
| —         | —          | —                                    |
