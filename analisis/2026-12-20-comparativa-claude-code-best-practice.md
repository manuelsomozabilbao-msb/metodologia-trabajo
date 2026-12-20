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

## 6. Lo que añade la rama `trabajo/copilot-2026-12-17`

Revisada el 20 dic: copia de la versión del trabajo (Copilot + Claude Code, Windows, GitLab).
Aporta justo lo que le falta a la versión de casa: **adaptar el agente a la tarea y al entorno**.

### 6.1 Niveles L0–L3: la verificación proporcional al riesgo

La versión de casa aplica a todo el mismo ciclo (tests base, suite local, `verify`,
`/code-review`, juez de hasta 3 rondas). La del trabajo fija un **nivel según lo que toca el
cambio**, y el nivel decide worktree, rama, tests, MR y juez:

| Nivel | Qué toca | Worktree / rama | Tests | Juez |
|---|---|---|---|---|
| L0 Consulta | Nada del repo (solo lee) | No: informe en el mensaje | No | No |
| L1 Herramienta | `scripts/`, `docs/`, `tests/` | Sí | Ejecución real del script | No |
| L2 Producto | `src/` | Sí | Los que exige el repo, solo el fichero nuevo en local | No |
| L3 Sensible | Escrituras a cuentas, contrato de API, esquema, CI, despliegue, secretos | Sí | Como L2 | Sí, 1 ronda, sin ejecutar tests |

**Frente a la referencia:** ninguna de las 12 metodologías que lista gradúa la verificación por
riesgo; todas aplican su ciclo entero o lo dejan a criterio. Los consejos más cercanos son
"prototype > PRD" y ajustar el *effort*. Es lo más original de la rama y merece volver a casa.

**Cómo encaja con Claude Code** (lo que la referencia documenta y la rama aún no usa): el nivel
puede fijar también **modelo y esfuerzo**. `create_session` acepta `model` y `effort`, y los
subagentes y skills los tienen en el frontmatter. Propuesta: L0 con `effort: low` (o el
subagente `Explore`), L1–L2 por defecto y L3 con `effort: high` y juez con `model: opus`. En la
nube, el L0 tampoco necesita rama: basta con sesión y respuesta.

### 6.2 "No repetir CI"

En local solo se ejecuta lo que CI no ve (la ejecución real) o el test recién escrito. Suite,
tipos y `docs:check` los pasa el pipeline. Choca con la versión de casa (`delegar` §2 y §4.1:
tests base y suite en local). Para casa es todavía más razonable: el CI de GitHub corre en la
PR, Auto-fix o `/steward` corrigen sus fallos, y la sesión en la nube puede suscribirse a la
actividad de la PR en vez de vigilarla. **Matiz:** en L3 el juez de casa sí ejecuta los tests de
los criterios. Lo mantendría ahí, porque "ejecuta los tests relevantes; no te bastes con que
existan" es lo que lo distingue de una lectura.

### 6.3 `encargo` como skill (y no como regla en `~/.claude/CLAUDE.md`)

En casa, "delega esto" es una regla del `CLAUDE.md` personal, que **no existe en la nube**. Una
sesión en la nube puede lanzar otra (`create_session`) pero no sabe redactar el encargo. La
rama lo resuelve con la skill `encargo`: entiende qué se pide, asigna nivel, redacta, espera el
OK, lanza con `worktree` solo en L1–L3 y comprueba al final que se aplicó el nivel (ni un L3 sin
juez ni un L0 con tests). Coincide con dos consejos de la referencia: "lo que haces a diario,
conviértelo en skill" y "`CLAUDE.md` corto". **Va al plugin junto con A2.**

### 6.4 Conocimiento del entorno escrito, "no lo descubras cada vez"

`delegar` del trabajo tiene una sección *Entorno de esta máquina*: rutas, `uv`, TLS, qué tests
fallan por el entorno y no por el cambio. Es exactamente la sección **Gotchas** de la
referencia (A3) y el consejo de que "run the tests" funcione a la primera. En casa el
equivalente es el entorno de la nube (`gh pr` bloqueado, ramas que no se pueden borrar, el
script que debe fallar). Confirma A3 y le da forma: una sección por entorno.

### 6.5 El juez lee las reglas duras del repo

El juez del trabajo comprueba también el `AGENTS.md` de la base (reglas duras), y no solo
`REVIEW.md`. La plantilla de casa ya tiene *Hard rules* en su `CLAUDE.md`, pero el juez no las
mira. Cambio de una línea en `juez.md`.

### 6.6 Error encontrado: la cabecera de `spec-plan` de casa no era YAML válido

La rama lo avisaba y está comprobado con `yaml.safe_load`: la `description` llevaba `: ` sin
comillas ("…bien entendidos: esos van…"). Según el cargador, eso deja la skill sin cargar o sin
su descripción, y entonces no se activa hablando. **Arreglado en esta misma rama** (descripción
entre comillas). Las otras tres cabeceras (`delegar`, `proyecto-nuevo`, `juez`) son válidas.
Prevención barata: un test en este repo que cargue el frontmatter de cada `SKILL.md` y agente.

### 6.7 Lo que no viene a casa

GitLab (`glab`, `DELEGAR_MR.md` fuera del repo), ClickUp, PowerShell y rutas de Windows: son del
trabajo. Tampoco "juez en una sola ronda": en casa las 3 rondas son baratas porque la sesión es
desatendida.

## 7. Prioridades revisadas (con la rama)

1. ~~Cabecera rota de `spec-plan`~~ ✅ hecho. Añadir el test de frontmatter.
2. **Niveles L0–L3 en `delegar`** + quitar de casa lo que repite CI (6.1, 6.2), con modelo y
   esfuerzo por nivel.
3. **Plugin completo** (A2 + 6.3): `spec-plan`, `proyecto-nuevo` y una skill `encargo`,
   sin rutas de la máquina, para que todo funcione en la nube.
4. **Hooks** (A1): los bloqueos deterministas, más estrictos en L3.
5. **Gotchas por entorno** (A3 + 6.4) y juez con reglas duras (6.5).
6. El resto de la sección 4 (M1–M5, B1–B5).

## 8. Resumen

| Área | Estado |
|---|---|
| Definir el trabajo (specs, criterios, alcance) | Por delante de la referencia |
| Verificar y revisar (juez, `verify`, `/code-review`) | Por delante; falta `/simplify` |
| Estado del proyecto y documentación | Sin equivalente en la referencia |
| **Hacer cumplir las reglas** (hooks, permisos) | **Por detrás**: todo es prosa, y ya ha fallado dos veces |
| **Distribución** (plugin, nube) | **A medias**: dos de las cuatro piezas no llegan a la nube |
| Escritura de skills (gotchas, frontmatter, `!comando`) | Por detrás en detalles |
| Planificación (rebanadas verticales, revisión del plan) | Bien, con dos mejoras pequeñas |
| **Adaptar la verificación al riesgo** (L0–L3) | Resuelto en la rama del trabajo; falta traerlo a casa. La referencia no lo tiene |

Siguiente paso: ver la sección 7 (prioridades revisadas con la rama `trabajo/copilot-2026-12-17`).
