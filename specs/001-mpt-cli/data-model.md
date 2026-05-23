# Phase 1 — Data Model: CLI `mpt`

Define la entidad de dominio y el esquema SQLite. Todo timestamp se
almacena en UTC como ISO 8601; la conversión a hora local sucede en la
capa de presentación.

---

## Entidad de dominio: `Prompt`

Representación tipada usada por toda la aplicación.

```python
@dataclass(frozen=True, slots=True)
class Prompt:
    id: int                  # asignado por SQLite (rowid)
    title: str               # no vacío, una sola línea
    content: str             # no vacío, multilínea permitido
    tags: tuple[str, ...]    # ordenado, sin duplicados
    created_at: datetime     # UTC
```

**Reglas de validación** (aplicadas en `models.Prompt.validate()` y en
`add` antes de persistir):

| Campo        | Regla                                             | FR        |
|--------------|---------------------------------------------------|-----------|
| `title`      | `len(title.strip()) > 0`; sin saltos de línea     | FR-007    |
| `content`    | `len(content.strip()) > 0`                        | FR-007    |
| `tags`       | Cada tag: `^[a-z0-9_-]+$`, lowercased, sin dups  | FR-001, edge case "Tags duplicados" |
| `created_at` | UTC, asignado por el sistema en `INSERT`          | FR-001    |
| `id`         | Entero positivo único, asignado por SQLite        | FR-002    |

**Sin transiciones de estado**: el modelo es inmutable post-creación
(no hay `edit` en este alcance — ver Assumptions del spec). El único
ciclo de vida es: *no existe → creado → eliminado*.

---

## Esquema SQLite

Archivo: ruta resuelta por `mpt/config.py` (ver research §5).

```sql
PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;          -- mejor concurrencia (edge case "Concurrencia")

CREATE TABLE IF NOT EXISTS prompts (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    content     TEXT    NOT NULL,
    created_at  TEXT    NOT NULL          -- ISO 8601 UTC
);

CREATE TABLE IF NOT EXISTS tags (
    name        TEXT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS prompt_tags (
    prompt_id   INTEGER NOT NULL,
    tag_name    TEXT    NOT NULL,
    PRIMARY KEY (prompt_id, tag_name),
    FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE,
    FOREIGN KEY (tag_name)  REFERENCES tags(name)  ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_prompts_created_at ON prompts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_prompt_tags_tag    ON prompt_tags(tag_name);
```

### Justificaciones de diseño

- **Tabla `tags` separada**: permite filtrar por tag exacto en O(log n)
  vía el índice (FR-009), y normaliza el vocabulario (evita "email" y
  "Email" como distintos — se lowercased en `add`).
- **`ON DELETE CASCADE` en `prompt_tags`**: borrar un prompt limpia
  automáticamente sus referencias (FR-018 — borrado idempotente).
- **`==ON DELETE RESTRICT` en `tags`**: evita borrar un tag si hay
  prompts referenciándolo (no hay comando de usuario que lo intente en
  v1, pero el constraint protege contra bugs futuros)==.
- **WAL journal**: SQLite con `journal_mode = WAL` permite lecturas
  concurrentes con escrituras, mitigando contención cuando dos `mpt`
  corren en paralelo (edge case "Concurrencia").
- **Sin `UNIQUE(title)`**: el usuario puede tener varios prompts con el
  mismo título (variantes A/B); el id es el identificador estable.

---

## Migraciones

V1: el esquema arriba es la versión inicial. `db.init_schema(conn)`
ejecuta los `CREATE TABLE IF NOT EXISTS` en la primera conexión. No hay
sistema de migraciones formal — para v1 no se necesita; el archivo
`prompts.db` cuenta solo con este esquema.

Futuras versiones añadirán una tabla `schema_version` con un único row
y migraciones idempotentes detrás de `db.migrate()`.

---

## Mapeo SQL → `Prompt`

`db.fetch_prompt(conn, id)`:

```sql
SELECT
    p.id, p.title, p.content, p.created_at,
    COALESCE(GROUP_CONCAT(pt.tag_name, ','), '') AS tags
FROM prompts p
LEFT JOIN prompt_tags pt ON pt.prompt_id = p.id
WHERE p.id = ?
GROUP BY p.id;
```

`db.list_prompts(conn, tag: str | None)`:

```sql
-- sin filtro
SELECT p.id, p.title, p.created_at,
       COALESCE(GROUP_CONCAT(pt.tag_name, ','), '') AS tags
FROM prompts p
LEFT JOIN prompt_tags pt ON pt.prompt_id = p.id
GROUP BY p.id
ORDER BY p.created_at DESC;

-- con filtro
SELECT p.id, p.title, p.created_at,
       COALESCE(GROUP_CONCAT(pt2.tag_name, ','), '') AS tags
FROM prompts p
JOIN prompt_tags pt  ON pt.prompt_id  = p.id AND pt.tag_name = ?
LEFT JOIN prompt_tags pt2 ON pt2.prompt_id = p.id
GROUP BY p.id
ORDER BY p.created_at DESC;
```

`db.search_prompts(conn, needle: str)`:

```sql
SELECT p.id, p.title, p.content, p.created_at,
       COALESCE(GROUP_CONCAT(pt.tag_name, ','), '') AS tags
FROM prompts p
LEFT JOIN prompt_tags pt ON pt.prompt_id = p.id
WHERE p.title   LIKE ? COLLATE NOCASE
   OR p.content LIKE ? COLLATE NOCASE
GROUP BY p.id
ORDER BY p.created_at DESC;
```

(El parámetro se construye en Python como `f"%{needle}%"`.)
