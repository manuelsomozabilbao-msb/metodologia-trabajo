# Tracking: documentación y seguimiento del proyecto

No es una skill: son ficheros que **el repositorio lleva desde el principio**, porque la CI corre
en el repositorio y lo tiene que ver cualquiera que lo toque (personas, otras máquinas, agentes en
la nube). El `docs/README.md` de la plantilla es la metodología en sí: qué se rellena en cada
trabajo nuevo, qué comprueba la CI y cómo se mantiene al día.

## La idea

1. Cada tipo de documento tiene una carpeta; `docs/README.md` dice cuál y cuándo cambia.
2. El estado (qué falta, qué está en curso) vive **solo** en `docs/tracking/`:
   - `T-n` decisión abierta → `ADR-NNNN` decisión tomada (`OPEN_TOPICS.md`);
   - `F-n` acción que espera a alguien (`FOLLOW_UPS.md`);
   - `P-n` plan y `S-n` spec en construcción (`SPECS.md`, lo rellena la skill spec-plan).
3. Lo generable se genera y la CI falla si se desfasa.
4. Enlaces, rutas citadas, IDs y specs se comprueban con tests.
5. El material de trabajo (specs, notas de la sesión) muere al cerrar: lo que importa queda en la
   documentación y en `tracking/`.

## Qué hay en `plantilla/`

| Ruta | Para qué |
|---|---|
| `docs/README.md` | **La metodología**: mapa de carpetas, *New work*, CI, reglas |
| `docs/tracking/OPEN_TOPICS.md` · `FOLLOW_UPS.md` · `SPECS.md` | Decisiones, acciones, planes y specs |
| `docs/architecture/decisions/` | Índice de ADRs (generado) y plantilla de ADR |
| `docs/archive/README.md` | Índice de documentos archivados |
| `CLAUDE.md` | Instrucciones para agentes: solo enruta |
| `scripts/docs/generate.py` | Generador con `--check` (índice de ADRs de ejemplo) |
| `tests/docs/test_doc_links.py` | Enlaces y rutas citadas existen |
| `tests/docs/test_tracking_ids.py` | IDs T y F únicos, "next free ID", ninguna T abierta con F gemela |
| `tests/docs/test_specs.py` | `SPECS.md` y `docs/specs/` cuadran: ficheros, estados, carpetas de plan, IDs P y S |
| `ci/` | Job `docs:check` para GitLab y GitHub |

## Montarla en un proyecto

1. Copia el contenido de `plantilla/` a la raíz del repo sin pisar nada: si ya hay `CLAUDE.md`
   o `docs/README.md`, fusiónalos a mano.
   ```bash
   rsync -a --ignore-existing "<metodología>/tracking/plantilla/" .
   ```
   `<metodología>` es este repo: en el Mac, su carpeta; desde las skills del plugin,
   `${CLAUDE_PLUGIN_ROOT}`, que lo trae instalado (también en la nube).
2. En `tests/docs/test_doc_links.py`, ajusta las carpetas de primer nivel de `_REPO_PATH`
   (`docs|src|scripts|tests`) y las exclusiones de `_EXCLUDED`.
3. Copia el job de `ci/` que toque a `.gitlab-ci.yml` o `.github/workflows/`.
4. `git add -A`, `python scripts/docs/generate.py` y `python -m pytest -q tests/docs`
   (Python 3.10+ y pytest).
5. Sustituye los ejemplos `F-1` y `T-1` por las primeras entradas reales. `SPECS.md` empieza vacío.
6. Escribe en el `CLAUDE.md` el párrafo de qué es el proyecto.

Proyecto corto o de una persona: basta con `docs/README.md`, `FOLLOW_UPS.md` y los tests.

**Ojo:** los textos están en inglés y los tests buscan `## Open`, `## Done`, `## Decided` y
"next free ID". Si se traducen, hay que ajustar los tests. `test_doc_links.py` solo revisa
ficheros que git conoce: haz `git add` antes de probar.

## Origen

Extraída del backend de Converged.AI (nov. 2026) y evolucionada en el tema 4 del plan de
aprendizaje (`Spec_Driven_Development/`). El registro de cambios está en `../README.md`.
