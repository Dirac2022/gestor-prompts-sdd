# Phase 0 — Research: CLI `mpt`

Resoluciones técnicas para decisiones que no estaban explícitas en
`spec.md`. Cada entrada sigue el formato: **Decisión / Razón /
Alternativas consideradas**.

---

## 1. Librería de parsing de argumentos

**Decisión**: `argparse` (stdlib).

**Razón**: la constitución (Principio V) exige preferir stdlib cuando
haya alternativa razonable. Para 5 subcomandos planos con pocas opciones,
`argparse.ArgumentParser` + `add_subparsers()` es suficiente, no añade
deuda y es trivial de tipear (`argparse.Namespace` envuelto en
dataclasses tipadas justo después del parse). El binario `mpt` no
necesita las features avanzadas de Click/Typer (callbacks anidados,
completions automáticos), y evitar una dep externa ayuda al cumplimiento
del Principio V.

**Alternativas consideradas**:
- *Click 8.x*: maduro, ergonómico, pero añade dep y complica el typing
  estricto (los decoradores requieren stubs específicos para `mypy
  --strict`).
- *Typer*: excelente UX pero arrastra Click + Pydantic; no se justifica
  para 5 comandos simples.

---

## 2. Acceso a SQLite

**Decisión**: `sqlite3` stdlib directo con consultas SQL escritas a
mano, encapsuladas en `mpt/db.py`.

**Razón**: la constitución desaconseja ORMs pesados sin justificación; el
esquema es de 2 tablas (`prompts`, `tags`) + 1 join. SQL crudo es
auditable, rápido y elimina una dep. Las queries devuelven dataclasses
`Prompt` mediante un mapper en `db.py`, manteniendo tipado estricto.

**Alternativas consideradas**:
- *SQLAlchemy 2.x*: maduro y bien tipado, pero overkill para 2 tablas.
- *Peewee*: ligero pero un solo mantenedor activo; riesgo de
  desactualización (Principio V).
- *aiosqlite*: innecesario; un CLI síncrono no se beneficia de async.

---

## 3. Implementación de la búsqueda (`mpt search`)

**Decisión**: `LIKE '%texto%' COLLATE NOCASE` sobre `title` y `content`,
con índice secundario en `title` para acelerar.

**Razón**:
- Cubre el requisito (FR-011: subcadena insensible a mayúsculas).
- Es trivial de implementar y de testear.
- En 10 000 filas con contenidos de pocos KB, el scan completo en SQLite
  está bien dentro del presupuesto de SC-002 (<1 s en SSD).
- FTS5 (full-text search de SQLite) sería más rápido para colecciones
  enormes pero requiere ALTER schema cada vez que cambia un prompt y
  añade complejidad de migración.

**Alternativas consideradas**:
- *FTS5*: ganancia de rendimiento real solo en > 100 000 prompts;
  asumido fuera de alcance (Assumption de spec sobre orden de magnitud).
- *Búsqueda en memoria*: cargar todo y filtrar en Python — peor footprint
  y menos predecible.

---

## 4. Acceso al portapapeles

**Decisión**: `pyperclip ~= 1.9` como única dep runtime, con detección
explícita de fallo (`pyperclip.PyperclipException`) para degradar
grácilmente (FR-016).

**Razón**: cumple todos los criterios del Principio V:
- Versión 1.9.0 (estable, > 1.0).
- Releases recientes; mantenida.
- Licencia BSD-3-Clause.
- Sin alternativa razonable en stdlib (acceso a portapapeles requiere
  bindings nativos por OS).
- API mínima: `pyperclip.copy(text)` y captura de excepción.

**Alternativas consideradas**:
- *pyclip*: menos descargas, menos histórico.
- *xerox*: discontinuado.
- *Llamar a subprocess(`xclip`/`pbcopy`/`clip`)*: viable y sin dep
  externa, pero replica lo que `pyperclip` ya hace mejor. Es nuestra
  estrategia de fallback **interna** si `pyperclip` falla — la trampa de
  excepción permite logear "instala xclip" como hint.

---

## 5. Resolución de la ruta de la base de datos

**Decisión**: `mpt/config.py` resuelve la ruta en este orden:
1. Variable `MPT_DB_PATH` (override explícito, útil para tests y
   usuarios avanzados).
2. `$XDG_CONFIG_HOME/mpt/prompts.db` si `XDG_CONFIG_HOME` está definido.
3. `~/.config/mpt/prompts.db` por defecto (Linux/macOS; en Windows
   `pathlib.Path.home()` resuelve a `%USERPROFILE%`).

El directorio se crea con `mkdir(parents=True, exist_ok=True)` al
primer comando que necesite escribir o leer la base.

**Razón**: cumple FR-003 textualmente; respeta el estándar XDG; permite
override sin patchear código (esencial para tests determinísticos —
Principio II prohíbe sleeps/mocks sobre la DB).

**Alternativas consideradas**:
- Ruta hardcodeada `~/.config/mpt/prompts.db` sin XDG: rompe la
  convención freedesktop usada por usuarios Linux que mueven
  `XDG_CONFIG_HOME`.
- `platformdirs` lib: bien tipada y multiplataforma, pero añade dep para
  un caso de uso de ~10 líneas; no se justifica.

---

## 6. Empaquetado y entry point

**Decisión**: `pyproject.toml` con build backend `hatchling`. Define
`[project.scripts]`:

```toml
[project.scripts]
mpt = "mpt.cli:main"
```

Esto crea el ejecutable `mpt` en el `PATH` al `pip install`.

**Razón**: hatchling es el backend recomendado por PEP 517 actual; está
en el stdlib indirectamente (incluido en builds modernos de pip), tiene
configuración mínima en `pyproject.toml`, sin `setup.py` ni `setup.cfg`.

**Alternativas consideradas**:
- *setuptools*: maduro pero verboso; sin necesidad.
- *poetry*: lock-file riguroso, pero introduce su propio CLI y bloqueo
  de dep que añade fricción.
- *flit*: minimalista pero mantenido por una sola persona, menos
  releases.

---

## 7. Estrategia de testing

**Decisión**:
- *Unit tests* sobre módulos puros (`models`, `output`, `config`).
- *Integration tests* sobre cada subcomando vía `subprocess`/in-process
  invocando `cli.main(argv)` contra una DB temporal creada con
  `tmp_path` de pytest.
- Cobertura medida con `pytest-cov`; fallo si < 80 % (Principio II).
- Sin mocks de SQLite; sin mocks de `pyperclip` (se inyecta una
  implementación fake en tests vía monkeypatch del módulo `clipboard`).
- Sin `time.sleep` en tests; el reloj se controla pasando `now: datetime`
  como parámetro a las funciones que lo necesitan.

**Razón**: la constitución exige tests deterministas; mockear SQLite
oculta bugs reales de SQL; tests in-process son más rápidos que
subprocess. Inyectar clock evita flakiness por timestamps.

**Alternativas consideradas**:
- *Sólo subprocess*: más fiel pero más lento (~ms por test); reservado
  para 1-2 smoke tests end-to-end.
- *Mock total de DB*: rechazado por la constitución.

---

## 8. Lint, formato, tipos

**Decisión**:
- `ruff check` + `ruff format` (un solo binario, reemplaza
  black/isort/flake8).
- `mypy --strict` con `disallow_any_explicit = true`,
  `warn_unreachable = true`.
- `pip-audit` semanal vía CI.

**Razón**: alineado directamente con los principios I y V; ruff es
maduro (≥ 0.7), rápido (Rust), y converge la cadena de tooling.

**Alternativas consideradas**:
- *black + isort + flake8*: tres herramientas, mismo resultado, más
  lento, más config.
- *pyright*: tan riguroso como mypy pero requiere Node; mypy es pura
  stdlib python.

---

## 9. Aprobación final de gates

Todas las decisiones confirman cumplimiento con los 5 principios. No se
identificaron compromisos que requieran entradas en
**Complexity Tracking**.
