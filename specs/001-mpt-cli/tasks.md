---

description: "Task list for `mpt` CLI — feature 001-mpt-cli"
---

# Tasks: CLI `mpt` para Gestión de Prompts Personales

**Input**: Design documents from `/specs/001-mpt-cli/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli.md, quickstart.md (all present)

**Tests**: Per the project constitution (Principle II — Tests Obligatorios), `pytest` tests are MANDATORY for every functional change, and line coverage MUST stay ≥ 80 %. Test tasks below are REQUIRED, not optional.

**Organization**: Tasks are grouped by user story so each story can be implemented and validated as an independent MVP increment.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)
- File paths are absolute from repo root

## Path Conventions

- Source: `src/mpt/`
- Tests: `tests/unit/` (módulos puros) y `tests/integration/` (subcomandos contra DB temporal)
- Configuración: `pyproject.toml` en la raíz

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: project skeleton, build config, and tooling so the rest of the work can land.

- [X] T001 Create source/test directory tree: `src/mpt/`, `src/mpt/commands/`, `tests/unit/`, `tests/integration/` (with `__init__.py` placeholders where Python needs them)
- [X] T002 Create `pyproject.toml` at repo root with: build backend `hatchling`, runtime dep `pyperclip ~=1.9`, optional `[dev]` deps (`pytest ~=8.3`, `pytest-cov ~=5.0`, `mypy ~=1.13`, `ruff ~=0.7`, `pip-audit ~=2.7`), script entry `mpt = "mpt.cli:main"`, `[tool.ruff]` (line-length 100, `select = ["E","F","I","UP","B","SIM","TCH"]`), `[tool.mypy]` (`strict = true`, `python_version = "3.12"`), `[tool.pytest.ini_options]` (`addopts = "-ra --cov=src --cov-report=term-missing --cov-fail-under=80"`)
- [X] T003 [P] Create `.gitignore` entries for `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `.mypy_cache/`, `.ruff_cache/`, `htmlcov/`, `*.egg-info/`, `dist/`, `build/`

**Checkpoint**: `pip install -e ".[dev]"` runs cleanly and `pytest --collect-only` finds zero tests but exits successfully.

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: shared modules every user story phase depends on. **No US phase may start until this phase is complete.**

### Foundational implementation

- [X] T004 [P] Create `src/mpt/__init__.py` exposing `__version__ = "0.1.0"`
- [X] T005 [P] Create `src/mpt/errors.py` defining typed exceptions and their mapping to exit codes (e.g. `UsageError → 1`, `DataError → 2`, `EnvError → 3`); include a single helper `exit_code_for(exc: BaseException) -> int`
- [X] T006 [P] Create `src/mpt/config.py` exposing `resolve_db_path(env: Mapping[str, str] | None = None) -> Path` that honors `MPT_DB_PATH`, then `XDG_CONFIG_HOME`, then `~/.config/mpt/prompts.db` (per research §5)
- [X] T007 [P] Create `src/mpt/models.py` defining the immutable `Prompt` dataclass (per data-model.md §1) plus `validate_title`, `validate_content`, `normalize_tags` (lowercase, dedupe, regex `^[a-z0-9_-]+$`) raising `UsageError`/`DataError` from `errors.py`
- [X] T008 Create `src/mpt/db.py` with `connect(path: Path) -> sqlite3.Connection` (sets `PRAGMA foreign_keys=ON; journal_mode=WAL`), `init_schema(conn)` (runs CREATE TABLE / CREATE INDEX from data-model.md §2), `insert_prompt(conn, title, content, tags, now) -> int`, `fetch_prompt(conn, id) -> Prompt`, `list_prompts(conn, tag=None) -> list[Prompt]`, `search_prompts(conn, needle) -> list[tuple[Prompt, str]]` (Prompt + snippet), `delete_prompt(conn, id) -> bool` (depends on T007)
- [X] T009 [P] Create `src/mpt/clipboard.py` exposing `copy(text: str) -> ClipboardStatus` returning enum `OK | UNAVAILABLE`; wraps `pyperclip.copy` inside try/except `pyperclip.PyperclipException`
- [X] T010 [P] Create `src/mpt/output.py` with two writers: `human(...)` (tabular for list/search, plain for get) and `json_line(payload: dict) -> str`; helpers `format_table(rows, columns)`, `make_snippet(content, needle, window=40)`
- [X] T011 Create `src/mpt/cli.py` defining root `argparse.ArgumentParser(prog="mpt")` + subparsers registry + `main(argv: Sequence[str] | None = None) -> int` (returns exit code, no `sys.exit` inside) — with a stub `--help` working and unknown subcommand returning exit `1` (depends on T005)
- [X] T012 Create `src/mpt/__main__.py` so `python -m mpt` calls `sys.exit(cli.main())` (depends on T011)
- [X] T013 Create `tests/conftest.py` with fixtures: `tmp_db_path` (uses `tmp_path`), `frozen_now` (a fixed `datetime`), `fake_clipboard` (monkeypatches `mpt.clipboard.copy` to record calls), `run_mpt` (helper that invokes `cli.main(argv)` capturing stdout/stderr/exit code)

### Foundational tests (REQUIRED — Principle II)

- [X] T014 [P] Unit tests for `Prompt` validation in `tests/unit/test_models.py`: empty title/content rejected, tags lowercased + deduped + regex-validated, immutability respected
- [X] T015 [P] Unit tests for `resolve_db_path` in `tests/unit/test_config.py`: `MPT_DB_PATH` wins, then `XDG_CONFIG_HOME`, then default; missing parent directory is OK (caller creates it)
- [X] T016 [P] Unit tests for `db.py` in `tests/unit/test_db.py`: schema init is idempotent, insert+fetch round-trip preserves UTC timestamp, list ordering DESC, list filter by tag, search case-insensitive, delete cascades `prompt_tags`
- [X] T017 [P] Unit tests for `clipboard.copy` in `tests/unit/test_clipboard.py`: returns `OK` when `pyperclip.copy` succeeds, returns `UNAVAILABLE` when it raises `PyperclipException` (use monkeypatch on `pyperclip`)
- [X] T018 [P] Unit tests for `output.py` in `tests/unit/test_output.py`: JSON serialization is one line, table aligns columns, snippet truncates around the needle with `...` markers
- [X] T019 [P] Unit tests for `errors.exit_code_for` in `tests/unit/test_errors.py`: each exception class maps to its documented exit code; unknown exception falls back to `1`

**Checkpoint**: `pytest tests/unit/ --cov=src/mpt --cov-fail-under=80` passes; `mypy --strict src` is clean; `ruff check .` is clean. **User-story work can now begin.**

---

## Phase 3: User Story 1 — Capturar y recuperar un prompt (Priority: P1) 🎯 MVP

**Goal**: el usuario puede ejecutar `mpt add` para guardar un prompt y `mpt get <id>` para imprimirlo + copiarlo al portapapeles. Cubre FR-005 a FR-007 y FR-014 a FR-017.

**Independent Test**: ejecutar `mpt add --title "x" --content "y"`, capturar el id devuelto, luego `mpt get <id>` y verificar que imprime `y` y que `clipboard.copy` se invocó con `y` (vía `fake_clipboard`). Funciona también el modo degradado cuando el portapapeles no está disponible.

### Tests for User Story 1 (REQUIRED — Principle II) ⚠️

> ==**NOTE: Write these tests FIRST, ensure they FAIL before implementation**==

- [X] T020 [P] [US1] Integration tests for `mpt add` in `tests/integration/test_add.py` covering: (a) modo flags `--title --content --tags`, (b) modo interactivo cuando faltan flags, (c) rechazo de título o contenido vacíos con exit code `2`, (d) `--json` emite `{"id": N, "created_at": "..."}` en una sola línea, (e) primera ejecución crea el archivo `prompts.db` en una ruta temporal
- [X] T021 [P] [US1] Integration tests for `mpt get` in `tests/integration/test_get.py` covering: (a) imprime el contenido literal en stdout sin extras, (b) invoca `clipboard.copy` con el contenido exacto, (c) cuando `fake_clipboard` retorna `UNAVAILABLE` emite advertencia a stderr y sigue con exit `0`, (d) `--no-copy` no invoca clipboard y devuelve `clipboard: "skipped"` en `--json`, (e) id inexistente → exit `2` + mensaje "Prompt no encontrado", (f) id no numérico → exit `1`

### Implementation for User Story 1

- [X] T022 [P] [US1] Implement `src/mpt/commands/add.py` exposing `add_args(subparsers)` (registra `--title/--content/--tags/--json`) y `run(args, conn, now_fn) -> int`: valida, normaliza tags, persiste vía `db.insert_prompt`, escribe salida humana o JSON
- [X] T023 [P] [US1] Implement `src/mpt/commands/get.py` exposing `add_args(subparsers)` (`ID`, `--no-copy`, `--json`) y `run(args, conn, clipboard) -> int`: obtiene el prompt, lo imprime, copia al portapapeles salvo `--no-copy`, mapea fallos según contracts/cli.md
- [X] T024 [US1] Wire `add` and `get` subparsers into `src/mpt/cli.py` (importa los módulos en T022/T023 y los registra antes de `parse_args`); abre la conexión SQLite vía `db.connect(resolve_db_path())` y la pasa a cada `run` (depends on T022, T023)

**Checkpoint**: ejecutar `mpt add --title t --content c --json` seguido de `mpt get <id> --json` end-to-end contra una DB temporal. **MVP entregable.**

---

## Phase 4: User Story 2 — Navegar la colección por tag (Priority: P2)

**Goal**: `mpt list` muestra todos los prompts; `mpt list --tag <tag>` filtra. Cubre FR-008 a FR-010.

**Independent Test**: añadir 3 prompts con tags distintos (vía `db.insert_prompt` directamente para no depender de US1), ejecutar `mpt list` y verificar 3 filas ordenadas DESC; ejecutar `mpt list --tag <existente>` y verificar el filtrado.

### Tests for User Story 2 (REQUIRED — Principle II) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T025 [P] [US2] Integration tests for `mpt list` in `tests/integration/test_list.py` covering: (a) DB vacía → "No hay prompts guardados" + exit `0`, (b) orden DESC por fecha de creación, (c) filtro `--tag` devuelve solo coincidencias exactas, (d) `--json` devuelve `{"prompts": [...]}` con array vacío admitido, (e) columnas humanas alineadas según contracts/cli.md

### Implementation for User Story 2

- [X] T026 [P] [US2] Implement `src/mpt/commands/list_cmd.py` exposing `add_args(subparsers)` (`--tag`, `--json`) y `run(args, conn) -> int`: invoca `db.list_prompts(tag=args.tag)`, formatea humano/JSON via `output.py`
- [X] T027 [US2] Wire `list` subparser into `src/mpt/cli.py` (depends on T026)

**Checkpoint**: US1 + US2 funcionan independientemente. Un usuario nuevo puede `add` varios prompts y `list` los suyos.

---

## Phase 5: User Story 3 — Buscar por texto libre (Priority: P2)

**Goal**: `mpt search <texto>` localiza prompts por subcadena case-insensitive en título o contenido. Cubre FR-011 a FR-013.

**Independent Test**: poblar 2 prompts (uno con "resumen" en contenido, otro sin), ejecutar `mpt search resumen` y verificar 1 resultado con snippet; `mpt search xyz` → "Sin resultados" exit `0`.

### Tests for User Story 3 (REQUIRED — Principle II) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T028 [P] [US3] Integration tests for `mpt search` in `tests/integration/test_search.py` covering: (a) match en título, (b) match en contenido, (c) case-insensitive ("Resumen" matches "resumen"), (d) sin resultados → "Sin resultados" + exit `0`, (e) `--json` devuelve `{"results": [...]}` con `id`, `title`, `snippet`, (f) snippet contiene el needle rodeado de contexto

### Implementation for User Story 3

- [X] T029 [P] [US3] Implement `src/mpt/commands/search.py` exposing `add_args(subparsers)` (positional `TEXTO`, `--json`) y `run(args, conn) -> int`: invoca `db.search_prompts(args.text)`, formatea humano/JSON con `output.make_snippet`
- [X] T030 [US3] Wire `search` subparser into `src/mpt/cli.py` (depends on T029)

**Checkpoint**: tres flujos (`add`/`get`, `list`, `search`) coexisten sin interferencias.

---

## Phase 6: User Story 4 — Eliminar prompts con confirmación (Priority: P3)

**Goal**: `mpt delete <id>` borra con confirmación interactiva (o `--yes`). Cubre FR-018 a FR-020.

**Independent Test**: insertar un prompt; ejecutar `mpt delete <id>` con stdin simulado respondiendo "n" → prompt sigue presente; volver a ejecutar y responder "y" → prompt borrado; ejecutar `mpt delete 99999` → exit `2` sin prompt de confirmación.

### Tests for User Story 4 (REQUIRED — Principle II) ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [X] T031 [P] [US4] Integration tests for `mpt delete` in `tests/integration/test_delete.py` covering: (a) confirmación con "y"/"s"/"yes"/"sí" borra; cualquier otra respuesta cancela e imprime "Cancelado"; (b) `--yes` salta confirmación; (c) id inexistente → exit `2` sin pedir confirmación; (d) `--json` devuelve `{"id": N, "deleted": true|false, "reason"?: "cancelled"}`; (e) `ON DELETE CASCADE` deja `prompt_tags` limpio (verificar contando filas)

### Implementation for User Story 4

- [X] T032 [P] [US4] Implement `src/mpt/commands/delete.py` exposing `add_args(subparsers)` (`ID`, `--yes`/`-y`, `--json`) y `run(args, conn, stdin) -> int`: verifica existencia, pide confirmación a `stdin` salvo `--yes`, llama a `db.delete_prompt`, formatea salida
- [X] T033 [US4] Wire `delete` subparser into `src/mpt/cli.py` (depends on T032)

**Checkpoint**: los 5 subcomandos del contrato están operativos. La feature está funcionalmente completa.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: finalizar gates de calidad de la constitución y verificar el contrato end-to-end.

- [X] T034 [P] Crear `README.md` en la raíz con badges, sinopsis del CLI, ejemplos rápidos y un link a `specs/001-mpt-cli/quickstart.md` para detalle
- [X] T035 [P] Ejecutar `mypy --strict src` y corregir cualquier hallazgo (Principio I)
- [X] T036 [P] Ejecutar `ruff check . && ruff format --check .` y corregir cualquier hallazgo (Principio I)
- [X] T037 [P] Ejecutar `pytest --cov=src --cov-report=term-missing --cov-fail-under=80`; añadir tests para cubrir cualquier línea bajo el umbral (Principio II)
- [X] T038 Ejecutar `pip-audit` y resolver cualquier vulnerabilidad reportada (Principio V); registrar resultado en el PR
- [X] T039 [P] Validar el `quickstart.md` end-to-end: ejecutar cada comando contra un `MPT_DB_PATH` temporal y confirmar que las salidas coinciden con los ejemplos documentados

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sin dependencias — puede comenzar de inmediato.
- **Foundational (Phase 2)**: depende de Setup; **bloquea todas las user stories**.
- **User Story 1 (P1, MVP)**: depende de Foundational; entrega valor por sí sola.
- **User Story 2 (P2)**: depende de Foundational; puede correr en paralelo con US3/US4 una vez Foundational está lista.
- **User Story 3 (P2)**: depende de Foundational; paralela a US2/US4.
- **User Story 4 (P3)**: depende de Foundational; paralela a US2/US3.
- **Polish (Phase 7)**: depende de que todas las user stories deseadas estén completas.

### Within Each User Story

- Tests primero (la consigna del template + Principio II); deben FALLAR antes de implementar.
- Implementación de cada comando (`add.py`, `get.py`, etc.) — paralelizable porque viven en archivos distintos.
- Cableado en `cli.py` — secuencial dentro del story (único archivo); pero los distintos stories pueden cablear sus subparsers en paralelo, ya que cada uno añade su propio `add_parser(...)` en una sección independiente del subparsers registry.

### Parallel Opportunities

- Foundational T004–T010 (excepto T008 que depende de T007, y T011/T012 que dependen de T005) son paralelizables: 8 archivos distintos.
- Foundational tests T014–T019: todos paralelizables.
- Cada US tests + implementación de comando: la pareja `test_<cmd>.py` + `commands/<cmd>.py` puede escribirse en paralelo si el equipo es ≥ 2 personas.
- US1, US2, US3, US4: tras Foundational, ejecutables en paralelo por desarrolladores distintos.

---

## Parallel Example: User Story 1

```bash
# Lanzar tests + implementación en paralelo (mismo módulo lógico, archivos distintos):
Task T020: "Integration tests for `mpt add` in tests/integration/test_add.py"
Task T021: "Integration tests for `mpt get` in tests/integration/test_get.py"
Task T022: "Implement src/mpt/commands/add.py"
Task T023: "Implement src/mpt/commands/get.py"

# Después, secuencialmente:
Task T024: "Wire add + get subparsers into src/mpt/cli.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 únicamente)

1. Completar Phase 1: Setup (~30 min).
2. Completar Phase 2: Foundational (~3-4 h, especialmente T008 + tests).
3. Completar Phase 3: User Story 1 (~2 h).
4. **STOP & VALIDATE**: probar `mpt add` + `mpt get` manualmente; confirmar cobertura ≥ 80 %.
5. Demo / dogfood: el equipo empieza a usar `mpt` solo con captura+recuperación.

### Incremental Delivery

1. Setup + Foundational → fundación lista.
2. US1 → MVP demoable (capturar + recuperar).
3. US2 → listar y filtrar.
4. US3 → buscar por texto.
5. US4 → borrar.
6. Polish → release v0.1.0.

### Parallel Team Strategy

Con dos developers tras Foundational:

- Dev A: US1 (P1, MVP).
- Dev B: US2 + US3 (ambos P2, fáciles).
- Tras integrar, ambos colaboran en US4.
- Ambos en Polish.

---

## Notes

- [P] = diferentes archivos, sin dependencias.
- [Story] = mapea la tarea al story para trazabilidad.
- Tests siempre primero por story; **deben fallar** antes de implementar.
- Cada user story es un incremento independientemente testable y demoable.
- Commit recomendado tras cada checkpoint (final de cada phase).
- Evitar: cross-story dependencies en el mismo archivo que rompan la independencia.

---

## Validación de formato

✅ Todas las tasks siguen `- [ ] TID [P?] [Story?] Descripción con ruta`.
✅ Setup (T001–T003) y Foundational (T004–T019) no llevan `[Story]`.
✅ US1–US4 llevan etiqueta de story en cada task.
✅ Polish (T034–T039) sin `[Story]`.
✅ Cada task indica rutas de archivo concretas.
