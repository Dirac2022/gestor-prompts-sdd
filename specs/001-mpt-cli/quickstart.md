# Quickstart: `mpt`

Cómo levantar el proyecto localmente, ejecutar los tests, y probar el
CLI en un par de minutos.

## Requisitos previos

- Python 3.12 o superior.
- `pip` ≥ 23.
- Una herramienta de portapapeles del sistema (opcional, para `mpt
  get`):
  - Linux X11: `sudo apt install xclip` (o `xsel`).
  - Linux Wayland: `sudo apt install wl-clipboard`.
  - macOS: `pbcopy` viene preinstalado.
  - Windows: `clip` viene preinstalado.

## Instalación en modo desarrollo

```bash
git clone <repo-url>
cd gestor-prompts
git checkout 001-mpt-cli

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -e ".[dev]"
```

`pip install -e ".[dev]"` instala el paquete en modo editable y trae las
dependencias de desarrollo (`pytest`, `pytest-cov`, `mypy`, `ruff`,
`pip-audit`).

## Verificar gates de calidad (constitución)

```bash
ruff check .
ruff format --check .
mypy --strict src
pytest --cov=src --cov-report=term-missing --cov-fail-under=80
pip-audit
```

Los cinco comandos deben pasar antes de cualquier merge (Principio I,
II y V de la constitución).

## Primer uso

```bash
# Añadir un prompt (modo interactivo)
mpt add
# > Título: saludo formal
# > Contenido (Ctrl-D al terminar):
# > Eres un asistente profesional…
# > Ctrl-D
# > Tags (coma-separados, vacío para omitir): email
# prompt #1 guardado

# Listar
mpt list
# ID   TITLE           TAGS    CREATED
#   1  saludo formal   email   2026-05-22 18:48

# Buscar
mpt search formal
#   1  saludo formal   "...saludo *formal*..."

# Recuperar (imprime + copia al portapapeles)
mpt get 1
# Eres un asistente profesional…

# Borrar (pide confirmación)
mpt delete 1
# Borrar prompt #1 'saludo formal'? [y/N]: y
# prompt #1 borrado
```

## Variables de entorno

| Variable           | Efecto                                                     |
|--------------------|------------------------------------------------------------|
| `MPT_DB_PATH`      | Ruta absoluta al archivo `prompts.db`. Pisa la default.    |
| `XDG_CONFIG_HOME`  | Si está, la DB vive en `$XDG_CONFIG_HOME/mpt/prompts.db`.  |

## Tests aislados

Los tests usan `tmp_path` de pytest para crear una DB temporal por test;
nunca tocan `~/.config/mpt/prompts.db` del usuario.

```bash
# Tests rápidos por subcomando
pytest tests/integration/test_add.py -v
pytest tests/unit/ -v

# Toda la suite con cobertura
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

## Validar el contrato CLI

`specs/001-mpt-cli/contracts/cli.md` define el contrato; los tests de
integración (`tests/integration/test_*.py`) lo verifican comando por
comando: códigos de salida, formato JSON, comportamiento ante errores.

## Troubleshooting

- **`mpt: command not found` tras `pip install -e`**: comprueba que el
  venv está activado y que `pip show mpt` lista la versión.
- **`mpt get` advierte sobre portapapeles**: instala la herramienta del
  sistema (ver Requisitos previos). El contenido sigue saliendo por
  stdout (FR-016).
- **`mpt list` no muestra nada**: la DB acaba de crearse; añade un
  prompt con `mpt add`.
- **`pytest --cov-fail-under=80` falla**: añade tests para las líneas
  faltantes mostradas en `term-missing` (Principio II).
