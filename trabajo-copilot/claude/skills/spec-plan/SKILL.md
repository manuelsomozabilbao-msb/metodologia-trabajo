---
name: spec-plan
description: 'Baja una necesidad (prompt, tarea, idea) a un plan P-n y specs S-n con criterios de aceptación comprobables, y lleva su seguimiento en docs/tracking/SPECS.md hasta cerrarlas. Usar cuando el usuario pida "baja esto a plan/specs", "haz una spec", "planifica esto", "aprueba/verifica/cierra la spec S-n o el plan P-n", o antes de delegar una tarea a un agente. No usar para cambios pequeños o bien entendidos: esos van directos al código.'
---

# spec-plan

Convierte una necesidad en algo que un agente puede ejecutar y una persona puede verificar.
Depende de la metodología de tracking del repositorio: el estado vive en
`docs/tracking/SPECS.md` y el contenido en `docs/specs/`. Si el `docs/README.md` del proyecto
dice algo distinto, manda el proyecto.

Plantillas: `templates/plan.md` y `templates/spec.md`, junto a este fichero.

## 0. Antes de empezar

- Si el repo **no tiene `docs/tracking/SPECS.md`**, dilo y ofrece montar la plantilla de
  tracking desde `C:\src\metodologia-trabajo\tracking\plantilla\`
  (siguiendo su `LEEME.md`; en Windows, sin `rsync`: copia sin pisar ficheros existentes y
  fusiona a mano). Si el repo ya tiene tracking propio (p. ej. `Perf_AI-Automations`: T-n, F-n,
  ADRs, tests en `tests/unit/docs`), monta solo lo que falta (`SPECS.md`, `docs/specs/`,
  `test_specs.py`), adaptado a sus rutas, y espera el sí del usuario: es un cambio del repo
  compartido. Sin tracking, no escribas specs sueltas.
- **ClickUp es el nivel de arriba**: si la necesidad viene de una tarea de ClickUp, ponla en el
  campo *Tracker* del plan o la spec (`ClickUp: <task_id>`). En ClickUp no se citan P-n ni S-n; se
  comenta el avance en lenguaje no técnico (ver `~/.claude/CLAUDE.md`).
- **¿Hace falta?** Si el cambio es pequeño o está bien entendido y el proyecto ya tiene su
  arquitectura y su CI documentadas, dilo y propón ir directo al código. Spec
  solo cuando hay que definir: varias piezas, alcance difuso o trabajo que se va a delegar.

## 1. Baja la necesidad (`DRAFT`)

1. Copia la necesidad **literal**; no la reescribas.
2. Haz como mucho 3–5 preguntas, solo las que cambian el alcance o los criterios. Lo que sea una
   decisión que el usuario no puede tomar ahora: `T-n` en `OPEN_TOPICS.md`, enlazada.
3. ¿Una pieza o varias? Varias piezas que se pueden construir y mergear por separado → **plan**
   con una spec por pieza. Una sola → **spec** sin plan.
4. Toma los siguientes IDs libres de `SPECS.md` y crea los ficheros:
   - plan: `docs/specs/P-n-<nombre>/plan.md`, y sus specs `S-n-<nombre>.md` en la misma carpeta;
   - spec sin plan: `docs/specs/S-n-<nombre>.md` (quita un `../` a sus enlaces).
5. Cada criterio de aceptación dice **cómo se comprueba** (comando, test o "manual: qué mirar").
   Si va a delegarse, todos deben ser comprobables por comando o test.
6. Entradas en `## Open` de `SPECS.md` como `DRAFT`, con el formato de sus *Entry rules*, y sube
   los "next free ID".
7. Tests de docs del repo (`python -m pytest -q tests/docs`, o `tests/unit/docs` en
   `Perf_AI-Automations`) y **para**: enseña el plan y las specs y pide revisión.

## 2. Aprobación (`APPROVED`)

Cuando el usuario aprueba: estado `APPROVED` en `SPECS.md`. Rellena *Implementation steps* de
cada spec: cada paso nombra sus criterios; avisa si algún criterio queda sin paso. No se aprueba
una spec con una `T-n` que la bloquee.

## 3. Construcción (`IN PROGRESS`)

- Respeta el orden y las dependencias del plan.
- Estado `IN PROGRESS` y rama o MR en la entrada.
- En una sesión con worktree ("trabaja la S-n") o delegada ("delega la S-n"): la rama y la PR
  citan `S-n`.
- El *Out of scope* de la spec es vinculante: lo que surja fuera de él es otra spec, una `F-n` o
  una `T-n`, no se hace en esta.

## 4. Verificación (`VERIFIED`)

Ejecuta la comprobación de cada criterio y anota el resultado en *Verification* (dónde corrió:
local, pipeline, juez). Solo si pasan todos, `VERIFIED`. Si alguno falla, sigue en
`IN PROGRESS` y di cuál.

## 5. Cierre (`CLOSED` o `DROPPED`)

"Cierra la spec S-n":

1. Lo que debe durar va a su documento: `architecture/`, `operations/`, `guides/`.
2. Decisiones de alcance amplio → ADR (y `python scripts/docs/generate.py`); las que siguen
   abiertas → `T-n`. Lo que queda pendiente y espera a alguien → `F-n`.
3. Anota en *On close* de la spec a dónde fue cada cosa (sirve para revisarlo antes de borrar).
4. Borra el fichero de la spec; la entrada pasa a `## Done` como una línea con fecha y MR.
5. Si era la última spec abierta de su plan, comprueba el *Done when* del plan y ciérralo igual:
   borra la carpeta del plan y deja su línea en `## Done`.
6. Tests de docs del repo (`tests/docs` o `tests/unit/docs`).

`DROPPED`: igual, pero con el motivo en la línea de *Done*.

## Reglas

- El estado solo en `SPECS.md`; nunca en los ficheros de plan o spec.
- Una spec ≈ una página y una MR. Si crece, se parte.
- Criterios antes que pasos: el plan de implementación se comprueba contra los criterios.
- Las specs mueren al cerrar; lo que importa queda en la documentación y en `tracking/`.
