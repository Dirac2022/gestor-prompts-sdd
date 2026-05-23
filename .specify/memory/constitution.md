<!--
SYNC IMPACT REPORT
==================
Version change: (sin versión previa) → 1.0.0
Tipo de cambio: MAJOR — ratificación inicial; reemplaza placeholders del template.

Principios definidos (ratificación inicial):
  I.   Código Limpio y Tipado Estático Estricto (Python 3.12+)
  II.  Tests Obligatorios con pytest (cobertura ≥ 80%)
  III. Almacenamiento Local con SQLite — Sin Dependencia de Cloud
  IV.  UX de CLI: Comandos Cortos y Claros
  V.   Dependencias Maduras y Mantenidas

Secciones añadidas:
  - Restricciones Técnicas
  - Flujo de Desarrollo y Calidad
  - Governance

Secciones eliminadas: ninguna (era una plantilla).

Templates revisados:
  ✅ .specify/templates/plan-template.md — "Constitution Check" delega
     dinámicamente al archivo de constitución; no requiere edición.
  ✅ .specify/templates/spec-template.md — sin referencias a principios
     concretos; sigue siendo válido.
  ✅ .specify/templates/tasks-template.md — actualizado: tests dejan de
     ser OPCIONALES y pasan a ser OBLIGATORIOS para alinearse con el
     Principio II.
  ✅ .specify/templates/checklist-template.md — genérico, sin cambios.
  ✅ CLAUDE.md — minimal stub, sin cambios necesarios.

TODO diferidos: ninguno.
-->

# Gestor de Prompts — Constitución del Proyecto

## Principios Fundamentales

### I. Código Limpio y Tipado Estático Estricto (Python 3.12+)

Todo código de producción DEBE estar escrito en Python 3.12 o superior y DEBE
incluir anotaciones de tipo completas en funciones, métodos públicos y
estructuras de datos. El proyecto DEBE pasar `mypy --strict` (o `pyright` en
modo estricto equivalente) sin errores antes de cualquier merge. Se PROHÍBE
el uso de `Any` salvo en fronteras justificadas con un comentario que
explique la razón. El código DEBE seguir PEP 8 y formatearse con `ruff`
(formato + lint); commits con violaciones de lint o formato no se aceptan.

**Razón**: El tipado estricto convierte clases enteras de errores en fallos
en tiempo de revisión en lugar de producción. La uniformidad de estilo
elimina debates subjetivos en code review.

### II. Tests Obligatorios con pytest (Cobertura ≥ 80%)

Todo cambio funcional DEBE incluir tests escritos con `pytest`. La cobertura
de líneas medida por `coverage.py` sobre el código de producción DEBE ser
≥ 80% en cada PR; un PR que reduzca la cobertura por debajo del umbral o
por debajo del nivel previo se RECHAZA. Los tests DEBEN ser deterministas
(sin orden de ejecución implícito, sin dependencia de la red, sin sleeps
arbitrarios). Para cada bug corregido DEBE existir al menos un test de
regresión que falle sin el fix y pase con él.

**Razón**: La cobertura mínima protege contra regresiones silenciosas y
documenta el contrato real del código mejor que cualquier prosa.

### III. Almacenamiento Local con SQLite — Sin Dependencia de Cloud

Toda persistencia DEBE realizarse en SQLite local (archivo en el sistema
del usuario). Se PROHÍBE introducir dependencias de servicios cloud,
servidores remotos obligatorios, telemetría externa o autenticación
gestionada por terceros. El proyecto DEBE funcionar completamente offline
después de la instalación inicial. Cualquier integración opcional con
servicios externos DEBE poder deshabilitarse sin degradar la funcionalidad
core.

**Razón**: La portabilidad, privacidad del usuario y simplicidad
operacional son objetivos no negociables; la dependencia en cloud
introduce costos, latencia, complejidad de auth y riesgos de privacidad
incompatibles con un gestor local.

### IV. UX de CLI: Comandos Cortos y Claros

Cada comando expuesto al usuario DEBE tener un nombre corto (idealmente
≤ 8 caracteres) y un verbo unívoco que describa su acción. La salida DEBE
ser legible para humanos por defecto y soportar `--json` para consumo
programático. Los mensajes de error DEBEN indicar (1) qué falló, (2) por
qué, y (3) qué acción puede tomar el usuario para resolverlo. Cada comando
DEBE responder a `--help` con sinopsis, ejemplos y códigos de salida. Se
PROHÍBEN flags ambiguas (ej. `-r` que signifique cosas distintas en dos
subcomandos).

**Razón**: La herramienta vive en el terminal del usuario; la fricción de
recordar sintaxis es el factor dominante en su adopción y retención.

### V. Dependencias Maduras y Mantenidas

Cada nueva dependencia (runtime o dev) DEBE cumplir TODOS los siguientes
criterios antes de añadirse a `pyproject.toml`:

- Versión estable ≥ 1.0.0 (o equivalente público).
- Último release en los últimos 12 meses.
- Mantenimiento activo (issues respondidos, releases regulares).
- Licencia compatible (MIT, BSD, Apache-2.0, MPL-2.0, PSF).
- Sin alternativa razonable en la librería estándar.

Añadir una dependencia que no cumple estos criterios requiere justificación
escrita en el PR y aprobación explícita. Las dependencias DEBEN fijarse
con rangos compatibles (`^X.Y` o `~=X.Y`) y auditarse mediante
`pip-audit` en CI.

**Razón**: Cada dependencia es un compromiso futuro de mantenimiento y un
vector potencial de supply-chain; las librerías abandonadas son una de las
causas más comunes de deuda técnica a largo plazo.

## Restricciones Técnicas

- **Lenguaje**: Python 3.12+ exclusivamente; no se usa otro lenguaje en
  el código de producción salvo SQL embebido para SQLite.
- **Almacenamiento**: SQLite (vía `sqlite3` stdlib o un wrapper aprobado);
  no se admiten ORMs pesados sin justificación explícita.
- **Distribución**: paquete instalable vía `pip` desde PyPI o repositorio
  git; binarios opcionales construidos con `pyinstaller` u otra
  herramienta aprobada.
- **Plataformas soportadas**: Linux, macOS, Windows (al menos las dos
  primeras DEBEN tener CI verde antes de release).
- **Sin servicios externos en runtime**: ningún binario ni feature core
  DEBE requerir conectividad de red para operar.

## Flujo de Desarrollo y Calidad

- **CI obligatorio**: cada PR DEBE pasar lint (`ruff`), tipos
  (`mypy --strict`), tests (`pytest`), cobertura (≥ 80%) y auditoría de
  dependencias (`pip-audit`).
- **Code review**: al menos una revisión humana aprobada antes del merge;
  el revisor verifica conformidad con los principios I–V.
- **Convenciones de commits**: mensajes en imperativo, ≤ 72 caracteres en
  la primera línea; cuerpo opcional explicando el porqué.
- **Branching**: trabajo en ramas `feature/<nombre>` o `fix/<nombre>`,
  merge a `main` solo vía PR.
- **Versionado del producto**: SemVer (MAJOR.MINOR.PATCH); breaking
  changes en CLI requieren bump MAJOR y nota en el changelog.

## Governance

Esta constitución prevalece sobre cualquier otra práctica o preferencia
no documentada. En caso de conflicto entre estos principios y código,
documentación o decisiones ad-hoc, prevalece la constitución.

**Procedimiento de enmienda**:

1. Abrir PR modificando `.specify/memory/constitution.md`.
2. Justificar el cambio: motivación, principios afectados, impacto en
   templates y código existente.
3. Determinar bump de versión según las reglas de SemVer aplicadas a la
   constitución (ver abajo).
4. Aprobar y mergear el PR; ejecutar `/speckit-constitution` para
   propagar los cambios a templates y guías.

**Versionado de la constitución (SemVer)**:

- **MAJOR**: remoción o redefinición incompatible de un principio
  existente, o cambio de gobierno que invalide acuerdos previos.
- **MINOR**: adición de un nuevo principio o sección con guías
  materialmente nuevas.
- **PATCH**: clarificaciones, correcciones de redacción, ajustes no
  semánticos.

**Cumplimiento**: todo PR DEBE verificar conformidad con los principios
I–V durante la revisión. Las violaciones detectadas tras el merge se
tratan como bugs y se corrigen con la misma prioridad que un fallo de
producción.

**Version**: 1.0.0 | **Ratified**: 2026-05-22 | **Last Amended**: 2026-05-22
