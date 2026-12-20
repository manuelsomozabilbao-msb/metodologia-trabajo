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

> **Nota (20 dic, tras dividir los repos):** las secciones 6, 7 y 9 se escribieron cuando había
> un solo repo. Desde el 20 dic la versión del trabajo (Copilot + GitLab, niveles L0–L3) vive en
> [`metodologia-trabajo-havas`](https://github.com/manuelsomozabilbao-msb/metodologia-trabajo-havas)
> y este repo es solo el **personal** (Claude Code + GitHub, sin CI de tests). Lo que vale para el
> personal está en las secciones 10 y 11.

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
podría fijar también **modelo y esfuerzo** (`create_session` acepta `model` y `effort`).
**Corregido tras la sección 9:** no conviene. Boris Cherny usa el modelo más capaz y esfuerzo
alto para todo, porque hay que dirigirlo menos y acaba antes. El nivel debe variar el
**proceso** (rama, MR, juez), no la inteligencia. En la nube, el L0 tampoco necesita rama: basta
con sesión y respuesta.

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

## 7. Prioridades revisadas (con la rama) — sustituidas por la sección 11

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

## 9. La rama del trabajo frente a lo que recomienda Boris Cherny

Fuentes: sus hilos del 3 ene, 1 feb, 12 feb, 10 mar, 25 mar, 30 mar y 16 abr de 2026, y sus
entrevistas (YC, Pragmatic Engineer, Lenny), recogidas en `tips/` y `videos/` de la referencia.

### 9.1 Dónde la rama está más cerca de Boris que la versión de casa

| Boris | La rama |
|---|---|
| Setup "sorprendentemente vanilla"; "haz lo mínimo para encarrilar al modelo"; "no encajones al modelo" | Quita pasos: nada de tests base ni suite en local, y juez solo donde hay riesgo. Casa aplica el ciclo completo a todo |
| "Go fix the failing CI tests", confiar en CI y en Code Review en cada PR | "No repetir CI": el pipeline es la verificación de la suite |
| Un worktree aparte solo para análisis (leer logs, BigQuery) | L0 sin worktree ni rama: consulta y respuesta |
| Plan mode: ir y venir hasta que te guste el plan, y después dejarle que lo haga de una vez | `encargo`: redactar, enseñar y esperar el OK. Lo aprobado es el contrato |
| Specs detalladas antes de pasar el trabajo | Encargo con objetivo, contexto, criterios y fuera de alcance |
| Cada error de Claude va al `CLAUDE.md` para que no se repita | *Entorno de esta máquina*: lo que ya se descubrió no se vuelve a descubrir |

### 9.2 Dónde se aleja

1. **Recorta justo lo que Boris nunca recorta: que Claude pruebe su cambio de verdad.** Es su
   consejo número uno, repetido en enero y en abril: "dale a Claude una forma de verificar su
   trabajo, multiplica por 2–3 la calidad". Su `/go` hace siempre la prueba de punta a punta,
   luego `/simplify` y luego la PR. La rama dice bien el principio ("en local solo lo que CI no
   ve: la ejecución real"), pero su tabla lo contradice: en **L2 (`src/`) la ejecución real es
   "si el encargo lo pide"**. Lo que CI no ve es justo lo que no se debería quitar.
2. **Menos revisión en un contexto separado.** Para Boris, más tokens y contextos no
   correlacionados encuentran más bugs: un agente los mete y otro los ve. Pasa Code Review a
   todas las PRs. La rama deja L2 sin juez ni `code-review` y el L3 con un juez de una ronda que
   no ejecuta tests. En GitLab no hay Code Review gestionado, así que en L2 nadie mira el cambio
   con ojos frescos antes que tú.
3. **Sin hooks ni permisos.** Boris usa hooks para lo determinista (formatear, registrar,
   enrutar permisos) y permisos guardados en `settings.json`. La rama, como casa, lo confía todo
   a la prosa (punto A1).
4. **Mucha regla prescriptiva.** Boris avisa de que lo que funciona con un modelo deja de hacer
   falta con el siguiente ("en un mes no hará falta plan mode"; "si el `CLAUDE.md` crece,
   bórralo y empieza de cero"). Las tablas por nivel envejecen mejor porque hablan de **riesgo
   para ti**, no de cómo programar. Pero los pasos "ejecuta solo el fichero nuevo" o "no
   investigues los tests que fallan" son micro-instrucciones que habrá que podar.
5. **El mismo dato en dos sitios.** `uv`, `gcloud` y los tests que fallan por el entorno están
   a la vez en el `CLAUDE.md` personal y en `delegar` §3. Rompe tu propia regla de "un dato, un
   sitio" y la de Boris de un único `CLAUDE.md`. Debería estar solo en el `CLAUDE.md` (o en
   *Gotchas*) y que `delegar` lo enlace.
6. **Sin vigilar la PR después.** Boris tiene bucles (`/loop 5m /babysit`) que atienden los
   comentarios y los fallos de CI. La rama consulta el pipeline una vez. En GitLab tiene
   sentido, pero en casa hay `/steward` y suscripción a la PR.

### 9.3 Ajuste propuesto antes de traer los niveles a casa

Los niveles deciden **cuánta ceremonia** (worktree, rama, MR, juez, rondas), nunca **si Claude
prueba lo que ha hecho** ni **con cuánta inteligencia**:

| | L0 | L1 | L2 | L3 |
|---|---|---|---|---|
| Ejecución real del cambio | Es la tarea | Sí, si es ejecutable | **Sí, siempre que se pueda** (o "sin ejecución real" justificado en la PR) | Sí |
| Segundo contexto | — | — | **`/code-review` medium** o Code Review gestionado en la PR | Juez (hasta 3 rondas en casa) + `/code-review` |
| `/simplify` | — | — | Sí | Sí |
| Suite, tipos, docs | CI | CI | CI | CI |
| Modelo y esfuerzo | Los de siempre (altos) | ídem | ídem | ídem |

**Resumen:** la rama tiene la forma que defiende Boris (menos ceremonia, confiar en CI, la
aprobación del plan como contrato), pero ahorra en el sitio equivocado. Boris ahorra en
proceso y nunca en verificación. La rama ahorra también en verificación en L2, que es donde
está el código de producto.

## 10. Un flujo real sin persona en el bucle (tweet de @verynormaldev, 18 dic 2026)

[Tweet](https://x.com/verynormaldev/status/2134054182923489617): flujo con el que el agente abre
**y mergea** PRs solo (16 PRs en un día, 96 en 10 días según él; es una sola persona y no se
puede comprobar). App móvil, Claude como modelo, skills de terceros adaptadas.

| # | Su flujo | Mi personal | Lectura |
|---|---|---|---|
| 1 | Conversa con la IA con `grill-with-docs`, `to-spec` y `to-tickets` (Matt Pocock): spec cerrada y partida en issues, una por PR | `spec-plan`: P-n → S-n en `SPECS.md`, una spec ≈ una PR | La misma idea; yo con ficheros validados en vez de issues |
| 2 | Antes de programar aprueba de una vez lo que depende de él (textos, componentes, decisiones), y queda escrito | Aprobación de la spec, `T-n` que bloquean, OK al encargo | Igual: el agente nunca espera por mí a mitad |
| 3 | Una issue por worktree, `/tdd` (tests primero); un **hook obliga a cargar una skill** según lo que se toca | `delegar` en su worktree, un test por criterio si el proyecto tiene tests | El hook que carga skills es nuevo para mí |
| 4 | `/verify` propio: levanta la app, la recorre (Maestro), **capturas de antes y después**, revisa la base de datos; `/code-review` en paralelo | `verify` si el repo lo tiene; si no, ejecución real "si se puede" | **Lo que más le cambió el juego**, y donde más flojo estoy: depende de cada proyecto y nadie lo prepara |
| 5 | PR con capturas y criterios; **el CI falla si falta la evidencia**; `/babysit-pr` | La PR declara criterios y verificación; nadie lo comprueba | Mi regla, hecha determinista |
| 6 | Riesgo bajo/medio: mergea solo. **CI, hooks o migraciones: un hook lo bloquea** | Mergeo siempre yo | Bloqueo por zonas sensibles = A1 |
| 7 | `/retro` al cerrar cada ticket; un error repetido se convierte en una PR que añade un **check automático** (`/correct`) | Registro de cambios del README, a mano | Lo de Boris (cada error al `CLAUDE.md`), pero acabando en un check |

### 10.1 Qué significa para el personal, que no tiene CI de tests

Sin CI que pase tests, **toda la verificación ocurre dentro de la sesión**: la ejecución real y el
juez son la única red. Por eso el personal debe ir en la dirección contraria a "no repetir CI":

1. **Cada proyecto con una forma de ejecutarse y verse.** Es su punto 4 y el consejo número uno
   de Boris. Claude Code trae `/run` y `/verify`, y `run-skill-generator` guarda la receta de
   arranque del proyecto en `.claude/skills/run-<proyecto>/`. Que **`proyecto-nuevo` la genere**
   al arrancar (como hoy deja la CI de docs en verde) y que `delegar` la use siempre. Si un
   cambio no se puede ejecutar, la PR lo dice y el juez lo tiene en cuenta.
2. **Evidencia obligatoria.** Su CI falla si la PR no trae pruebas. En el personal lo más
   barato es que **el juez dé `CAMBIOS` si un criterio no tiene evidencia ejecutada** (salida de
   un comando, captura, test que corrió). Opcional y también barato: un job de GitHub Actions
   que solo lee la descripción de las PR `delegada/*` y falla si faltan *Criterios* o
   *Verificación* (no ejecuta tests, cuesta segundos).
3. **Bloqueo determinista de zonas sensibles** (A1): hooks del plugin que en sesiones delegadas
   impidan tocar `.github/workflows/`, `.claude/`, `REVIEW.md`, los criterios de la spec, y
   hacer push a `main`.
4. **Retro que acaba en un check, no en texto.** Al cerrar una delegación (o una spec), una
   pregunta: ¿ha fallado algo que ya había fallado? Si sí, se convierte en un *Gotcha* de la
   skill, un test de `tests/docs` o un hook. El registro del README ya tiene los primeros
   candidatos: script del entorno que debe fallar, `gh pr` bloqueado en la nube, ramas que la
   nube no puede borrar.

### 10.2 Lo que no tomaría (todavía)

- **Que el agente mergee solo.** Él lleva cientos de PRs construyendo esa confianza y lo dice
  ("prefiero ir más despacio"). `delegar` está en 📝 con una delegación real. Primero
  verificación, evidencia y hooks; el auto-merge, con historial.
- **Issues de GitHub en vez de `SPECS.md`**: mi tracking validado por CI es mejor para mí.
- **`/tdd` obligatorio**: en proyectos personales sin tests, la ejecución real aporta más que
  escribir tests para cada cambio.

## 11. Prioridades del personal (tras dividir los repos)

Fuera de este repo, al de trabajo: niveles L0–L3, "no repetir CI", `encargo` con niveles,
juez de una ronda.

1. ✅ **Cabecera de `spec-plan`** arreglada y **test de cabeceras** (`tests/test_cabeceras.py`,
   workflow `cabeceras`), 20 dic.
2. ✅ (20 dic, sin el job opcional de Actions) **Verificación sin CI** (10.1.1 y 10.1.2): receta `/run`-`/verify` por proyecto desde
   `proyecto-nuevo`, ejecución real siempre en `delegar`, juez que exige evidencia ejecutada.
   Sumar `/simplify` antes del juez (el `/go` de Boris).
3. ✅ **Hooks en el plugin** (A1 y 10.1.3): guardia de delegar, 20 dic.
4. ✅ (20 dic, 0.4.0) **Plugin completo** (A2): `spec-plan` y `proyecto-nuevo` dentro, sin rutas del Mac. Y una
   skill `encargo` **sin niveles** para que "delega esto" funcione también en la nube (hoy es
   una regla de `~/.claude/CLAUDE.md`, que allí no existe).
5. **Gotchas y retro** (A3 y 10.1.4).
6. El resto: frontmatter (M1), `!comando` (M2), rebanadas verticales (M3), revisión del plan
   (M4), squash (B1).
