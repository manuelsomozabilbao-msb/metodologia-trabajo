# Comparativa: mi metodología frente a `claude-code-best-practice`

Fecha: 20 dic 2026. Referencia: [shanraisshan/claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice)
(revisado el `main` de ese día: `README.md`, `best-practice/`, `development-workflows/`
(RPI, cross-model), `orchestration-workflow/` y los 84 consejos de *Tips and tricks*).

## 1. Qué es cada uno

| | `claude-code-best-practice` | `metodologia-trabajo` (este repo) |
|---|---|---|
| Naturaleza | **Catálogo**: cada función de Claude Code (skills, subagentes, hooks, settings, memoria…) con su referencia, un ejemplo y consejos con fuente (Boris Cherny, Thariq, Dex, Matt Pocock…) | **Proceso**: cómo se define, se delega y se demuestra el trabajo en mis proyectos |
| Flujo de trabajo | No propone uno propio: lista 12 metodologías (Spec Kit, Superpowers, BMAD, OpenSpec…) y concluye que todas convergen en **Research → Plan → Execute → Review → Ship**. Ejemplos: RPI y cross-model | Uno solo y cerrado: `proyecto-nuevo` → `spec-plan` (P/S) → sesión con worktree o `delegar` + `juez` → PR draft → cierre a `docs/` |
| Estado del proyecto | No lo trata (fuera de CLAUDE.md y planes en ficheros) | `tracking/`: T, F, ADR, P/S con IDs y **CI** que lo valida |
| Mecanismos usados | Todos: commands, agents, skills, hooks, rules, settings, MCP, plugins | Skills, un subagente, un plugin, CI. **Sin hooks, sin settings, sin rules** |

Conclusión corta: no compiten. El repo de referencia sirve como **lista de comprobación** contra
la que pasar mis piezas; casi todo lo que propone para *Plan*, *Review* y *Ship* ya está en mi
metodología, y lo que me falta es sobre todo **hacer deterministas** reglas que hoy son prosa.

## 2. Mi metodología pasada por su flujo (Research → Plan → Execute → Review → Ship)

| Fase | Lo que recomiendan | Lo que tengo | Valoración |
|---|---|---|---|
| **Research** | RPI: fase de investigación con veredicto GO/NO-GO antes de planificar; subagentes (Explore) para no ensuciar el contexto | `spec-plan` pasa directo a preguntas y borrador. No hay paso de investigación explícito | 🟡 hueco pequeño |
| **Plan** | Empezar en plan mode; que Claude te entreviste (AskUserQuestion); plan por fases con tests en cada una; **rebanadas verticales** (tracer bullets), no por capas; segundo Claude (o otro modelo) revisa el plan; specs detalladas antes de delegar | `spec-plan`: necesidad literal, 3–5 preguntas, P-n → S-n, criterios con *cómo se comprueba*, *fuera de alcance* vinculante, aprobación humana, T-n para lo no decidido | 🟢 más estricto que la referencia. Falta: rebanadas verticales explícitas y revisión del plan por un segundo agente |
| **Execute** | Worktrees en paralelo, `.worktreeinclude`, subagentes, `/goal`, auto mode en vez de `--dangerously-skip-permissions`, nube / routines | Sesión = worktree = rama = PR; `.worktreeinclude`; `delegar` en local o en la nube | 🟢 alineado |
| **Review** | "Prove to me this works"; contexto separado encuentra los bugs de otro; `/code-review`; skills de verificación de producto (`verify`); skill `/go` = probar e2e + `/simplify` + PR; cross-model QA | `delegar` §4: tests → `verify`/ejecución real → `/code-review` → **juez** de criterios y alcance (contexto limpio, solo lectura, 3 rondas) | 🟢 más completo que la referencia (el juez no existe allí). Falta `/simplify` |
| **Ship** | PRs pequeñas (p50 ≈ 118 líneas), **squash merge**, commit frecuente, `/ship` y `/steward` | PR draft, spec ≈ una página y una PR, borrar rama al mergear, Auto-fix / `/steward`, cierre de spec a `docs/` | 🟢 alineado. Squash no está fijado |

## 3. Lo que mi metodología hace y la referencia no

1. **Los criterios no son del agente.** Los fija y aprueba mi sesión; el delegado no puede
   escribirlos ni cambiarlos y el juez rechaza una rama que los toque. La referencia solo dice
   "escribe specs detalladas".
2. **Verificación humana separada** de los criterios comprobables por el agente, para que nadie
   dé por cumplido un criterio manual con una prueba sustituta.
3. **Protocolo de bloqueo**: entregar preguntas concretas en vez de un resultado a medias.
4. **Estado del proyecto versionado y validado por CI** (IDs únicos, enlaces, specs ↔ `SPECS.md`).
   Nada equivalente en la referencia.
5. **Las specs mueren al cerrar** y lo duradero pasa a `docs/`, ADR, T o F. La referencia deja
   los planes en `plans/` o `rpi/<feature>/` indefinidamente.
6. **Lecciones de uso real** (script del entorno que debe fallar, `gh pr` bloqueado en la nube,
   ramas que la nube no puede borrar), cada una con su arreglo.

## 4. Lo que me conviene adoptar (por prioridad)

### Alta

**A1. Pasar a hooks las prohibiciones de `delegar` que hoy son prosa.**
Consejo de la referencia: lo que debe cumplirse siempre va en hooks o `settings.json`, no en
texto ("still not 100% guaranteed"). Mi propio registro lo confirma: el 14 dic una sesión
delegada reescribió el script del entorno y otra abrió dominios de red pese a la regla. Los
plugins pueden traer hooks, así que irían en el plugin `metodologia`:

- `PreToolUse` sobre `Edit|Write`: bloquear cambios en `REVIEW.md`, `.claude/`, workflows de CI
  y en las secciones de criterios / *Out of scope* de la spec (dejando *Verification*).
- `PreToolUse` sobre `Bash`: bloquear `git push` a `main`/`master` o a la base, `--force` sin
  `--with-lease`, y `gh pr merge`.
- Que solo actúen en sesiones delegadas (por ejemplo, si la rama es `delegada/*`), para no
  molestar en el trabajo normal.

**A2. Meter `spec-plan` y `proyecto-nuevo` en el plugin y quitar las rutas fijas.**
Hoy van por enlace simbólico y citan `~/Documents/src/Metodologia_Trabajo/tracking/plantilla/`.
En la nube esa ruta no existe, así que "delega la S-n" funciona pero "baja esto a plan" no. La
referencia recomienda los plugins como forma de distribución. Moverlas al plugin y referenciar
la plantilla relativa al plugin. (El README ya lo apunta como "hasta probarlo".)

**A3. Sección `## Gotchas` en cada skill.**
Consejo de Thariq: es el contenido de más señal de una skill y crece con los fallos de Claude.
Mis gotchas existen pero están en el registro de cambios del README y en `delegar/Readme.md`,
que el agente no lee. Ejemplos para `delegar`: `gh pr create` falla en la nube (usar
`gh api`), no se pueden borrar ramas desde la nube, no tocar el entorno si el arranque falla.

### Media

**M1. Frontmatter que hoy no uso.**

- `delegar`: `disable-model-invocation: true` (solo debe arrancar con `/delegar`, nunca por
  iniciativa del modelo) y `argument-hint: "<encargo o S-n>"`.
- `juez`: `disallowedTools: Edit, Write, NotebookEdit` y `permissionMode: plan` refuerzan el
  "solo lectura" (Bash sigue permitido para tests); `maxTurns` acota su coste.
- `spec-plan`: `when_to_use` con las frases de activación, para descargar la `description`.

**M2. Contexto dinámico con `` !`comando` `` en `delegar`.**
Inyectar al invocar `git status --short`, la rama actual y la entrada de la spec en la base
(`git show origin/main:docs/tracking/SPECS.md`): el agente arranca con los datos reales en vez
de ir a buscarlos, y las comprobaciones previas de §2 quedan hechas.

**M3. Rebanadas verticales en `spec-plan`.**
Añadir a la regla de partir un plan en specs: cada S-n es una rebanada que atraviesa todas las
capas y se puede probar de punta a punta, no "S-1 base de datos, S-2 API, S-3 UI". Encaja con
"una spec ≈ una PR" y con que cada spec sea delegable por separado.

**M4. Revisión del plan antes de aprobarlo.**
El juez revisa la implementación, pero nadie revisa el plan. Paso opcional en `spec-plan` §1:
un subagente de contexto limpio (o otro modelo) critica plan y criterios como *staff engineer*
antes de enseñármelos: ¿criterios comprobables?, ¿huecos?, ¿rebanadas verticales?

**M5. `/simplify` en el ciclo de `delegar`.**
Tras `/code-review` y antes del juez, como la skill `/go` de Boris. Solo cambios de calidad;
el juez sigue mandando sobre el alcance.

### Baja

- **B1. Squash merge** en `proyecto-nuevo`: `gh repo edit --enable-squash-merge
  --enable-merge-commit=false --enable-rebase-merge=false`.
- **B2. Paso de investigación opcional** en `spec-plan` cuando el alcance es difuso: un
  subagente `Explore` resume el código afectado antes de las preguntas (Research de RPI, sin su
  maquinaria de 8 agentes).
- **B3. Medir el uso de las skills** (hook `PreToolUse` que registra invocaciones, o
  `/skill-doctor`) para pasar del ✅🧪📝 manual de `GUIA.md` a datos.
- **B4. `.claude/rules/` con `paths:`** en la plantilla de tracking: las reglas de documentación
  solo se cargan al tocar `docs/`. Hoy el `CLAUDE.md` tiene 38 líneas, así que no corre prisa.
- **B5. Higiene de sesión en `GUIA.md`**: nueva tarea = nueva sesión, `/rewind` mejor que
  corregir encima, `/compact` con pista. Es uso del harness, pero la guía es mi chuleta.

## 5. Lo que no adoptaría

- **Agentes por rol** (product-manager, ux-designer, CTO-advisor… de RPI): la referencia misma
  recomienda subagentes por funcionalidad y no por rol genérico, y en proyectos personales es
  ceremonia. Mi juez ya es el único rol que aporta: contexto separado con una pregunta concreta.
- **Carpetas de plan permanentes** (`rpi/<feature>/`, `plans/`): chocan con "las specs mueren
  al cerrar", que es mejor.
- **Command → Agent → Skill para todo**: útil para orquestaciones; mis piezas son skills que
  se activan hablando, y así lo quiero.
- **Agent teams, dynamic workflows, Ralph loop**: para tareas largas sin criterios cerrados.
  Mi `delegar` exige criterios cerrados, que es justo lo que los hace innecesarios.
- **Cross-model como norma**: lo dejaría como opción dentro de M4, no como paso fijo.

## 6. Resumen

| Área | Estado |
|---|---|
| Definir el trabajo (specs, criterios, alcance) | Por delante de la referencia |
| Verificar y revisar (juez, `verify`, `/code-review`) | Por delante; falta `/simplify` |
| Estado del proyecto y documentación | Sin equivalente en la referencia |
| **Hacer cumplir las reglas** (hooks, permisos) | **Por detrás**: todo es prosa, y ya ha fallado dos veces |
| **Distribución** (plugin, nube) | **A medias**: dos de las cuatro piezas no llegan a la nube |
| Escritura de skills (gotchas, frontmatter, `!comando`) | Por detrás en detalles |
| Planificación (rebanadas verticales, revisión del plan) | Bien, con dos mejoras pequeñas |

Siguiente paso propuesto: A1 + A2 + A3 como una spec en este repo, porque las tres afectan a lo
que ya ha fallado en uso real (delegaciones en la nube).
