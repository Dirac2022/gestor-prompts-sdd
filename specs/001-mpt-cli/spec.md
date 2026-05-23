# Feature Specification: CLI `mpt` para Gestión de Prompts Personales

**Feature Branch**: `001-mpt-cli`

**Created**: 2026-05-22

**Status**: Draft

**Input**: User description: "Un CLI llamado mpt que gestiona prompts personales. Cada prompt tiene titulo, contenido, tags, fecha de creacion. Comandos: mpt add para añadir un prompt nuevo, mpt list con filtro opcional por tag, mpt search <texto> que busca en titulo y contenido, mpt get <id> que imprime el prompt y lo copia al portapapeles, y mpt delete <id> con confirmacion. Almacenamiento en sqlite en ~/.config/mpt/prompts.db"

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Capturar y recuperar un prompt (Priority: P1)

Como persona que trabaja con LLMs, necesito guardar un prompt útil en un instante
y poder recuperarlo más tarde pegándolo directamente en cualquier aplicación.

**Why this priority**: Sin la pareja *guardar + recuperar* la herramienta no
entrega valor; cualquier comando adicional sobra si este ciclo no funciona.
Este story es por sí solo un MVP completo: capturar, almacenar, recuperar y
pegar.

**Independent Test**: ejecutar `mpt add` con título, contenido y tags;
verificar que aparece un identificador devuelto; abrir una nueva sesión de
terminal y ejecutar `mpt get <id>`; comprobar que (a) el contenido se imprime
en stdout y (b) queda copiado al portapapeles del sistema.

**Acceptance Scenarios**:

1. **Given** la base de datos no existe todavía, **When** el usuario ejecuta
   `mpt add` con título "saludo formal", contenido "Eres un asistente
   profesional…" y tag `email`, **Then** el sistema crea el archivo de base
   de datos, persiste el prompt con fecha de creación actual y devuelve un
   identificador único.
2. **Given** existe un prompt con id `7`, **When** el usuario ejecuta
   `mpt get 7`, **Then** el contenido completo se imprime en stdout, el
   portapapeles del sistema queda con el contenido del prompt, y el comando
   sale con código `0`.
3. **Given** existe un prompt y el portapapeles del sistema no está
   disponible, **When** el usuario ejecuta `mpt get <id>`, **Then** el
   contenido aún se imprime, el comando emite una advertencia legible en
   stderr y sale con código `0` (la salida principal sigue siendo útil).

---

### User Story 2 — Navegar la colección por tag (Priority: P2)

Como usuario con docenas de prompts, necesito ver mi colección y filtrarla
por tag para localizar rápidamente lo que necesito.

**Why this priority**: Necesario en cuanto la colección crece más allá de
unos pocos prompts. No bloquea el MVP pero la usabilidad cae rápidamente sin
él.

**Independent Test**: añadir varios prompts con tags distintos; ejecutar
`mpt list` (sin filtro) y verificar que aparecen todos; ejecutar
`mpt list --tag email` y verificar que solo se muestran los que tienen ese
tag.

**Acceptance Scenarios**:

1. **Given** existen 5 prompts en la base, 2 con tag `email`, **When** el
   usuario ejecuta `mpt list`, **Then** se muestran los 5 prompts con
   columnas `id`, `título`, `tags`, `fecha de creación`, ordenados de más
   reciente a más antiguo.
2. **Given** existen 5 prompts, 2 con tag `email`, **When** el usuario
   ejecuta `mpt list --tag email`, **Then** se muestran únicamente esos 2
   prompts.
3. **Given** la base de datos está vacía, **When** el usuario ejecuta
   `mpt list`, **Then** el sistema imprime un mensaje claro como "No hay
   prompts guardados" y sale con código `0`.

---

### User Story 3 — Buscar por texto libre (Priority: P2)

Como usuario que no recuerda el título exacto, necesito buscar por una
palabra que esté en el título o en el contenido del prompt.

**Why this priority**: Complementa el listado por tag cuando la colección es
grande o cuando el usuario recuerda contenido pero no el tag asignado.

**Independent Test**: añadir un prompt cuyo contenido incluya la palabra
"resumen"; ejecutar `mpt search resumen`; verificar que el prompt aparece en
los resultados aunque la palabra no esté en el título.

**Acceptance Scenarios**:

1. **Given** existen prompts con la palabra "resumen" en su contenido,
   **When** el usuario ejecuta `mpt search resumen`, **Then** se listan los
   prompts coincidentes con `id`, `título` y un fragmento de contexto.
2. **Given** ningún prompt coincide con el término, **When** el usuario
   ejecuta `mpt search xyz123`, **Then** el sistema imprime "Sin resultados"
   y sale con código `0`.
3. **Given** un prompt con la palabra "Resumen" (capital), **When** el
   usuario ejecuta `mpt search resumen`, **Then** el prompt aparece en los
   resultados (búsqueda insensible a mayúsculas).

---

### User Story 4 — Eliminar prompts obsoletos con confirmación (Priority: P3)

Como usuario, necesito borrar prompts que ya no uso, con una confirmación
explícita para no perder datos por error.

**Why this priority**: Importante para mantener la colección limpia, pero no
es crítico para el ciclo principal de captura/recuperación.

**Independent Test**: ejecutar `mpt delete <id>` sobre un prompt existente;
verificar que el sistema solicita confirmación; responder "no" y comprobar
que el prompt sigue presente; volver a ejecutar y responder "sí" para
verificar que se borra.

**Acceptance Scenarios**:

1. **Given** existe un prompt con id `3`, **When** el usuario ejecuta
   `mpt delete 3` y responde `n` (o cualquier respuesta distinta de `y`/`s`),
   **Then** el prompt no se elimina y el sistema imprime "Cancelado".
2. **Given** existe un prompt con id `3`, **When** el usuario ejecuta
   `mpt delete 3` y responde `y`, **Then** el prompt se elimina, una
   ejecución posterior de `mpt get 3` falla con mensaje "Prompt no
   encontrado" y código de salida distinto de `0`.
3. **Given** no existe un prompt con id `99`, **When** el usuario ejecuta
   `mpt delete 99`, **Then** el sistema imprime un error claro y no
   solicita confirmación.

---

### Edge Cases

- **Primera ejecución sin DB previa**: cualquier comando (incluido `list` o
  `search`) DEBE crear el directorio `~/.config/mpt/` y el archivo
  `prompts.db` con el esquema necesario antes de proceder. Una primera
  ejecución de `mpt list` sobre una base vacía DEBE responder "No hay
  prompts guardados", no fallar.
- **Identificador inválido**: `mpt get foo` o `mpt delete abc` DEBE emitir
  un error legible que indique que el id debe ser numérico, sin trace
  técnico.
- **Identificador inexistente**: `mpt get 9999` (no presente) DEBE emitir
  "Prompt no encontrado" y salir con código distinto de `0`.
- **Portapapeles no disponible**: si no hay herramienta de portapapeles
  instalada (entornos sin `xclip`/`wl-copy`/`pbcopy`/`clip`), `mpt get`
  DEBE imprimir el contenido y advertir, sin abortar.
- **Tags duplicados en `add`**: si el usuario pasa el mismo tag dos veces,
  el sistema DEBE deduplicarlos silenciosamente.
- **Contenido vacío**: `mpt add` con título o contenido vacíos DEBE
  rechazarse con un mensaje que indique el campo faltante.
- **Caracteres especiales en contenido**: el sistema DEBE manejar comillas,
  saltos de línea, emojis y texto multilínea sin truncado ni corrupción.
- **Concurrencia**: ==dos invocaciones simultáneas de `mpt add` NO DEBEN
  corromper la base ni perder datos (SQLite gestiona el lock por archivo)==.

## Requirements *(mandatory)*

### Functional Requirements

**Modelo de datos y persistencia**

- **FR-001**: El sistema MUST almacenar cada prompt con cuatro atributos:
  título (texto no vacío), contenido (texto no vacío), tags (lista de cero
  o más etiquetas), y fecha de creación (timestamp en zona horaria local).
- **FR-002**: El sistema MUST asignar a cada prompt un identificador único
  numérico, estable a lo largo del tiempo, mostrado al usuario tras
  cualquier operación de creación o listado.
- **FR-003**: El sistema MUST persistir los datos en
  `~/.config/mpt/prompts.db` (respetando `XDG_CONFIG_HOME` si está
  definido). El directorio y archivo se crean en la primera ejecución que
  los necesite.
- **FR-004**: ==El sistema MUST funcionar 100% offline; no debe realizar
  ninguna llamada de red==.

**Comando `mpt add`**

- **FR-005**: `mpt add` MUST permitir al usuario introducir título,
  contenido y tags (lista separada por comas) en una única invocación, ya
  sea por flags (`--title`, `--content`, `--tags`) o por entrada
  interactiva si no se proveen.
- **FR-006**: Tras crear un prompt, `mpt add` MUST imprimir el `id`
  asignado para que el usuario pueda usarlo de inmediato.
- **FR-007**: `mpt add` MUST rechazar (sin persistir) cualquier prompt con
  título vacío o contenido vacío.

**Comando `mpt list`**

- **FR-008**: `mpt list` (sin argumentos) MUST mostrar todos los prompts
  con columnas legibles: `id`, `título`, `tags`, `fecha de creación`,
  ordenados por fecha de creación descendente (más reciente primero).
- **FR-009**: `mpt list --tag <tag>` MUST filtrar mostrando únicamente los
  prompts que contienen exactamente ese tag.
- **FR-010**: Si la base está vacía o el filtro no encuentra resultados,
  `mpt list` MUST imprimir un mensaje informativo (no un error) y salir
  con código `0`.

**Comando `mpt search`**

- **FR-011**: `mpt search <texto>` MUST buscar el texto como subcadena
  insensible a mayúsculas tanto en el título como en el contenido.
- **FR-012**: Los resultados de `mpt search` MUST mostrar `id`, `título` y
  un fragmento contextual (snippet) que muestre dónde ocurre la
  coincidencia.
- **FR-013**: Si no hay resultados, `mpt search` MUST imprimir "Sin
  resultados" y salir con código `0`.

**Comando `mpt get`**

- **FR-014**: `mpt get <id>` MUST imprimir el contenido completo del
  prompt en stdout, sin metadatos adicionales que ensucien el pipe a otro
  comando.
- **FR-015**: `mpt get <id>` MUST copiar el contenido del prompt al
  portapapeles del sistema cuando exista herramienta de portapapeles
  disponible.
- **FR-016**: Si el portapapeles no está disponible, `mpt get` MUST
  imprimir el contenido y advertir por stderr, manteniendo código de
  salida `0`.
- **FR-017**: `mpt get <id>` con id inexistente o no numérico MUST fallar
  con un mensaje legible y código de salida distinto de `0`.

**Comando `mpt delete`**

- **FR-018**: `mpt delete <id>` MUST solicitar confirmación interactiva
  antes de borrar (respuesta por defecto = "no").
- **FR-019**: La confirmación solo procede al borrado si la respuesta es
  afirmativa explícita (`y`, `s`, `yes`, `sí`); cualquier otra respuesta
  cancela.
- **FR-020**: `mpt delete <id>` con id inexistente MUST emitir un error
  claro sin pedir confirmación.

**UX general**

- **FR-021**: Cada subcomando MUST responder a `--help` con sinopsis,
  ejemplos y códigos de salida posibles.
- **FR-022**: Cada subcomando MUST aceptar `--json` para emitir su salida
  estructurada en JSON (consumible por scripts).
- **FR-023**: Los mensajes de error MUST indicar qué falló y qué acción
  puede tomar el usuario; trazas técnicas internas NO DEBEN aparecer ante
  el usuario final.
- **FR-024**: Códigos de salida MUST seguir la convención: `0` = éxito,
  `1` = error de uso, `2` = error de datos (id no encontrado, etc.),
  `3` = error de entorno (no se puede crear el archivo, etc.).

### Key Entities

- **Prompt**: representa una pieza de texto que el usuario quiere
  reutilizar. Atributos:
  - `id` — entero único, asignado por el sistema.
  - `título` — texto no vacío, descriptivo (un único renglón).
  - `contenido` — texto no vacío, puede ser multilínea, sin límite duro de
    tamaño.
  - `tags` — colección de cero o más etiquetas de texto corto, sin
    duplicados.
  - `fecha de creación` — instante en que se persistió por primera vez.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Un usuario nuevo completa el ciclo *añadir → recuperar* en
  menos de **60 segundos** desde la instalación, sin leer documentación
  externa más allá de `--help`.
- **SC-002**: Buscar un término en una colección de 10 000 prompts
  devuelve resultados en menos de **1 segundo** sobre un disco SSD
  estándar.
- **SC-003**: **100 %** de los prompts añadidos persisten entre sesiones
  (verificado por re-apertura del CLI tras `add` y posterior `get`).
- **SC-004**: El **0 %** de los `mpt delete` ejecutados accidentalmente
  resulta en pérdida de datos (la confirmación bloquea todo borrado no
  intencional).
- **SC-005**: La curva de aprendizaje permite a un usuario invocar
  cualquiera de los 5 comandos correctamente al segundo intento sin
  consultar `--help`, gracias a nombres consistentes y mensajes de error
  accionables.

## Assumptions

- El usuario opera en un sistema Linux, distro Ubuntu con Python
  instalable python3; la herramienta no aspira a ser portátil a entornos sin
  Python.
- El portapapeles se accede mediante la herramienta nativa del sistema
  (`xclip` o `wl-copy` en Linux, `pbcopy` en macOS, `clip` en Windows). La
  instalación de esa herramienta es responsabilidad del usuario; el CLI
  degrada graciosamente si no está.
- ==Los tags son texto corto (sin espacios internos ni caracteres especiales
  más allá de `-` y `_`); el usuario que use comas o espacios en un tag
  obtendrá segmentación de tags involuntaria==.
- La colección esperada por usuario individual está en el orden de
  decenas a unos pocos miles de prompts; no es objetivo soportar
  colecciones de millones de entradas.
- El usuario interactúa con el CLI en una única máquina; la
  sincronización entre dispositivos queda fuera del alcance de esta
  versión (el archivo `prompts.db` puede ser sincronizado manualmente por
  el usuario si lo desea).
- La primera versión expone únicamente los 5 comandos descritos; edición
  in-place de prompts existentes, export/import masivo, y categorías
  jerárquicas quedan fuera de alcance.
