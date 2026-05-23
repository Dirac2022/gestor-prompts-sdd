# CLI Contract: `mpt`

Contrato externo del binario `mpt`. Define la sintaxis de cada
subcomando, los flags soportados, la forma de la salida (humana y
`--json`), y los códigos de salida.

## Convenciones globales

Todos los subcomandos comparten:

| Flag         | Significado                                                   |
|--------------|---------------------------------------------------------------|
| `--help`     | Imprime sinopsis, ejemplos y códigos de salida. Sale con `0`. |
| `--json`     | Emite salida estructurada por stdout (una sola línea JSON).   |
| `--db PATH`  | Override de la ruta a `prompts.db` (también `MPT_DB_PATH`).   |

**Códigos de salida globales** (FR-024):

| Código | Significado                                                    |
|--------|----------------------------------------------------------------|
| `0`    | Éxito.                                                         |
| `1`    | Error de uso (flags/args inválidos, formato malformado).       |
| `2`    | Error de datos (id no encontrado, contenido vacío, etc.).      |
| `3`    | Error de entorno (no se puede crear/leer el archivo de DB).    |

Los mensajes de error siempre van a stderr en formato `error: <qué>;
sugerencia: <acción>`.

---

## `mpt add`

**Sinopsis**:

```
mpt add [--title TITLE] [--content CONTENT] [--tags TAGS] [--json]
```

**Argumentos**:

- `--title TEXT`: título del prompt (no vacío, una línea). Si falta, se
  pide interactivamente en stdin.
- `--content TEXT`: contenido del prompt (multilínea permitido). Si
  falta, se pide interactivamente leyendo hasta EOF (`Ctrl-D`/`Ctrl-Z`).
- `--tags TEXT`: lista separada por comas, p. ej. `email,formal`. Si
  falta, se piden interactivamente (línea vacía = sin tags).

**Salida humana** (stdout):

```
prompt #7 guardado
```

**Salida `--json`**:

```json
{"id": 7, "created_at": "2026-05-22T16:48:31Z"}
```

**Códigos de salida**:

| Código | Cuándo                                                  |
|--------|---------------------------------------------------------|
| `0`    | Prompt creado correctamente.                            |
| `1`    | Flags malformados.                                      |
| `2`    | Título o contenido vacíos tras strip (FR-007).          |
| `3`    | No se pudo crear/escribir la DB.                        |

---

## `mpt list`

**Sinopsis**:

```
mpt list [--tag TAG] [--json]
```

**Argumentos**:

- `--tag TAG`: muestra solo prompts cuyo set de tags contenga `TAG`.

**Salida humana** (tabla, ordenada por fecha DESC):

```
ID   TITLE                          TAGS              CREATED
  7  saludo formal                  email             2026-05-22 18:48
  3  resumen reunión                work,resumen      2026-05-19 09:12
```

Si vacío:

```
No hay prompts guardados
```

**Salida `--json`**:

```json
{"prompts": [
  {"id": 7, "title": "saludo formal", "tags": ["email"], "created_at": "2026-05-22T16:48:31Z"},
  {"id": 3, "title": "resumen reunión", "tags": ["work", "resumen"], "created_at": "2026-05-19T07:12:05Z"}
]}
```

(Array vacío `{"prompts": []}` si no hay resultados.)

**Códigos de salida**:

| Código | Cuándo                                  |
|--------|-----------------------------------------|
| `0`    | Listado generado (incluso si vacío).    |
| `1`    | Flag desconocido.                       |
| `3`    | No se pudo leer la DB.                  |

---

## `mpt search`

**Sinopsis**:

```
mpt search TEXTO [--json]
```

**Argumentos**:

- `TEXTO` (posicional, obligatorio): subcadena buscada (case-insensitive)
  en `title` y `content`.

**Salida humana**:

```
ID   TITLE                          MATCH
  3  resumen reunión                "...generar un *resumen* ejecutivo..."
```

Si vacío:

```
Sin resultados
```

**Salida `--json`**:

```json
{"results": [
  {"id": 3, "title": "resumen reunión", "snippet": "...generar un *resumen* ejecutivo..."}
]}
```

**Códigos de salida**:

| Código | Cuándo                                           |
|--------|--------------------------------------------------|
| `0`    | Búsqueda ejecutada (con o sin coincidencias).    |
| `1`    | `TEXTO` ausente.                                 |
| `3`    | No se pudo leer la DB.                           |

---

## `mpt get`

**Sinopsis**:

```
mpt get ID [--no-copy] [--json]
```

**Argumentos**:

- `ID` (posicional, entero positivo).
- `--no-copy`: no intenta copiar al portapapeles (útil para pipes).

**Comportamiento**:

- Imprime el contenido **crudo** en stdout (sin metadatos, sin
  envoltura) — diseñado para `mpt get 7 | pbcopy` o piping a archivos.
- Salvo `--no-copy`, intenta copiar al portapapeles. En caso de fallo,
  imprime advertencia a stderr y sigue (FR-016).

**Salida humana** (stdout):

```
<contenido literal del prompt>
```

**Salida `--json`**:

```json
{"id": 7, "title": "saludo formal", "content": "...", "tags": ["email"], "created_at": "2026-05-22T16:48:31Z", "clipboard": "ok"}
```

`clipboard` puede ser `"ok"`, `"skipped"` (`--no-copy`), o
`"unavailable"`.

**Códigos de salida**:

| Código | Cuándo                                                  |
|--------|---------------------------------------------------------|
| `0`    | Prompt encontrado e impreso (clipboard ok o degradado). |
| `1`    | `ID` no es entero positivo.                             |
| `2`    | `ID` no existe.                                         |
| `3`    | No se pudo leer la DB.                                  |

---

## `mpt delete`

**Sinopsis**:

```
mpt delete ID [--yes] [--json]
```

**Argumentos**:

- `ID` (posicional, entero positivo).
- `--yes` (o `-y`): salta la confirmación interactiva (para scripts).

**Comportamiento** (FR-018, FR-019, FR-020):

1. Si `ID` no existe → error inmediato, sin pedir confirmación.
2. Si `ID` existe y no se pasa `--yes`, prompt:

   ```
   Borrar prompt #3 'resumen reunión'? [y/N]:
   ```

3. Solo `y`, `s`, `yes`, `sí` (case-insensitive) confirman; cualquier
   otra entrada cancela.

**Salida humana**:

- Confirmado y borrado: `prompt #3 borrado`
- Cancelado: `Cancelado`

**Salida `--json`**:

```json
{"id": 3, "deleted": true}
```

o

```json
{"id": 3, "deleted": false, "reason": "cancelled"}
```

**Códigos de salida**:

| Código | Cuándo                                          |
|--------|-------------------------------------------------|
| `0`    | Borrado realizado o cancelado por el usuario.   |
| `1`    | `ID` malformado.                                |
| `2`    | `ID` no existe.                                 |
| `3`    | No se pudo escribir la DB.                      |

---

## Tabla resumen de comandos

| Comando        | Args / Flags                          | Exit codes válidos | FRs cubiertos          |
|----------------|---------------------------------------|--------------------|------------------------|
| `mpt add`      | `--title --content --tags --json`     | 0,1,2,3            | FR-005–007, 022, 023   |
| `mpt list`     | `--tag --json`                        | 0,1,3              | FR-008–010, 021, 022   |
| `mpt search`   | `TEXTO --json`                        | 0,1,3              | FR-011–013, 021, 022   |
| `mpt get`      | `ID --no-copy --json`                 | 0,1,2,3            | FR-014–017, 021, 022   |
| `mpt delete`   | `ID --yes --json`                     | 0,1,2,3            | FR-018–020, 021, 022   |
