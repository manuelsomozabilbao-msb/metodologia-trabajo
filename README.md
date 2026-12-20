# Metodología de trabajo

> **¿Qué tengo y cómo lo uso?** → [`GUIA.md`](GUIA.md), la guía rápida para no olvidar nada.

Mi forma de trabajar con Claude Code en mis proyectos personales (GitHub). **Claude Code es el
harness**: sesiones en paralelo, cada una en su worktree, nube, seguimiento de PRs y revisión.
Esta metodología no lo repite: añade lo que Claude Code no trae, que es **cómo se define y se
demuestra el trabajo**. Esta carpeta es la **fuente única** (repo privado
`metodologia-trabajo`): lo instalado en la máquina apunta aquí.

| Pieza | Qué resuelve | Qué es | Dónde se instala | Qué la activa |
|---|---|---|---|---|
| [`tracking/`](tracking/LEEME.md) | El conocimiento y el trabajo pendiente del proyecto: docs, decisiones (T), acciones (F), ADRs, specs (P/S) y su CI | Plantilla de ficheros del repositorio | **Repositorio**: se copia la plantilla (tiene que estar ahí porque la CI corre ahí) | Que el repositorio lo lleve; su `CLAUDE.md` enruta. Se monta cuando lo pido; si un proyecto no lo tiene, Claude lo propone (regla en `~/.claude/CLAUDE.md`) |
| [`spec-plan/`](spec-plan/SKILL.md) | Bajar una necesidad a plan (`P-n`) y specs (`S-n`) con criterios comprobables, y llevarlas hasta cerrarlas | Skill del plugin `metodologia` (`/metodologia:spec-plan`) | **Usuario**: plugin `metodologia@metodologia-trabajo` | Invocarla. Solo cuando algo necesita definirse |
| [`delegar/`](delegar/Readme.md) + [`encargo/`](encargo/SKILL.md) | Que una tarea bien definida (o una spec) la haga un agente solo hasta una PR en draft, revisada por un juez | Plugin `metodologia`: skill `encargo` (redacta y lanza), skill `/metodologia:delegar` (el contrato) + subagente `juez` + guardia (hook) | **Usuario**: plugin `metodologia@metodologia-trabajo`. En la nube, entorno `delegar`, cuyo script lo instala (ver `delegar/Readme.md`) | Decir "delega esto" en una sesión |
| [`proyecto-nuevo/`](proyecto-nuevo/SKILL.md) | Arrancar un proyecto: carpeta + repo privado en GitHub + tracking con CI en verde | Skill del plugin `metodologia` (`/metodologia:proyecto-nuevo`) | **Usuario**: plugin `metodologia@metodologia-trabajo` | Decir "empezamos el proyecto X" |

**Trabajo en paralelo** (antes, la pieza `tarea`): una sesión de la app de Claude Code en su
propio worktree (o `claude --worktree <nombre>` en la terminal), con un `.worktreeinclude` en
el repo para copiar `.env` y similares. Ver *Trabajo en paralelo* en `GUIA.md`.

## Cómo encajan

```
necesidad ──(¿hay que definirla?)──no──▶ código directamente (en la sesión o en una sesión con worktree)
     │ sí
     ▼
spec-plan: P-n → S-n  ──registra estado──▶  tracking: docs/tracking/SPECS.md (+ T, F, ADR)
     │                                              ▲
     ▼                                              │ lo que dura pasa a docs/ al cerrar
sesión con worktree: "trabaja la S-n"  ──PR───────┘ los ficheros de spec se borran
  o "delega la S-n"  (agente solo + juez → PR draft)
```

- **spec-plan depende de tracking** (escribe en `SPECS.md`); tracking no depende de nada.
- **delegar** usa los criterios de la spec si la hay; si no, los del encargo que apruebo.
- En un proyecto con la arquitectura y la CI ya documentadas, una feature normal **no** usa
  spec-plan: va directa, con las preguntas de *New work* del `docs/README.md` del proyecto.

## Instalación en una máquina nueva

```bash
# Todo va en el plugin "metodologia" (marketplace en este mismo repo):
# proyecto-nuevo, spec-plan, encargo, delegar, el juez, la guardia y la plantilla de tracking.
claude plugin marketplace add manuelsomozabilbao-msb/metodologia-trabajo
claude plugin install metodologia@metodologia-trabajo
# Para editar la metodología, el repo donde quieras (p. ej. ~/Documents/src/Metodologia_Trabajo).
gh repo clone metodologia-trabajo "$HOME/Documents/src/Metodologia_Trabajo"
```

Necesita `python3` (la guardia). La primera vez que `spec-plan` o `proyecto-nuevo` lean la
plantilla del plugin (está en `~/.claude/plugins/`, fuera del proyecto) Claude pedirá permiso de
lectura: "permitir siempre". Y en `~/.claude/CLAUDE.md`, la sección *Mi metodología de
trabajo*, ya sin la regla de "delega esto" (ahora es la skill `encargo`).

**Desde la versión anterior (enlaces simbólicos):** borra los enlaces para no tener cada skill
dos veces, y actualiza el plugin:

```bash
rm ~/.claude/skills/spec-plan ~/.claude/skills/proyecto-nuevo
claude plugin marketplace update metodologia-trabajo
claude plugin update metodologia@metodologia-trabajo
```

**GitHub:** Homebrew → `brew install gh` → `gh auth login -h github.com -p https -w -s workflow`
→ `gh auth setup-git`. Para sesiones en la nube, la app de Claude con acceso a todos los repos
(github.com/settings/installations); al crear la sesión, entorno `delegar` y el repo de trabajo
(el script del entorno clona `metodologia-trabajo`, que es público).

## Registro de cambios

| Fecha | Cambio |
|---|---|
| 17 nov 2026 | Creada a partir de los temas 2 (`CICD_Avanzado/01_metodologia_tareas_worktree/`) y 4 (`Spec_Driven_Development/01_metodologia_docs_tracking/`). tarea: línea `Spec:` en `TASK.template.md`, regla en `CLAUDE-tareas.md` y aviso en `tarea cerrar` (solo zsh). tracking: deja de ser skill; `SPECS.md` con planes y specs, `test_specs.py`, `docs/README.md` con *New work* y *Continuous integration*. spec-plan: skill nueva con plantillas de plan y spec. SpecKit retirado: skills de `~/.claude/skills/` y `specify-cli` (uv) |
| 18 nov 2026 | La carpeta sale de `path learning/` a `~/Documents/src/Metodologia_Trabajo/` (rutas actualizadas en `~/.zshrc`, `~/.claude/CLAUDE.md`, enlace de la skill y documentos). Borrada la copia antigua `CICD_Avanzado/01_metodologia_tareas_worktree/`; su `pendientes.md` pasa a `tarea/`. Regla global: todo proyecto nuevo monta tracking al arrancar; en repos existentes se ofrece una vez |
| 25 nov 2026 | Mac personal conectado a GitHub (Homebrew, `gh` con token ampliado, identidad git noreply). `tarea push` soporta GitHub: primer push abre PR draft con `gh pr create` y el Objetivo de TASK.md como cuerpo (solo zsh). Probado de punta a punta en el repo privado `tarea-sandbox` |
| 25 nov 2026 | Regla de tracking menos estricta: se monta cuando lo pido con lenguaje natural, y si un proyecto no lo tiene Claude lo propone y espera mi sí (antes se montaba solo en proyectos nuevos). Textos de tarea neutros MR/PR y regla de CI válida para GitLab CI y GitHub Actions |
| 25 nov 2026 | Cuarta pieza **delegar**: skill `/delegar` (criterios → código → tests → juez → MR/PR draft, bloqueo con preguntas, prohibiciones) y subagente `juez` de solo lectura (máx. 3 rondas). Regla "delega esto" en `~/.claude/CLAUDE.md` (redacta el encargo, lo enseña y espera OK). `tarea delegar` admite `@archivo` para encargos de varias líneas. Probado con Claude simulado |
| 25 nov 2026 | Skill **proyecto-nuevo**: al empezar un proyecto crea carpeta (ubicación preguntada), repo privado en GitHub, lo deja listo para `tarea` (`origin/HEAD`, `tarea.base main`, borrar rama al mergear) y monta tracking con su workflow de GitHub Actions en verde |
| 25 nov 2026 | `GUIA.md`: guía rápida de uso (qué digo / qué ejecuto, recorrido de un proyecto, estado de cada pieza, qué hay instalado) |
| 9 dic 2026 | **Plugin en la nube probado:** entorno `delegar` sin secretos con el repo de trabajo y `metodologia-trabajo`. Su script instala el plugin desde la copia local (`/home/user/metodologia-trabajo`), porque desde GitHub no tiene credenciales. La sesión ve `metodologia:delegar` y `metodologia:juez` |
| 9 dic 2026 | **Plugin `metodologia`** (tema 10, A2): el repo es también un marketplace (`.claude-plugin/`) y `delegar` + `juez` se instalan como plugin (`/metodologia:delegar`, `metodologia:juez`) en vez de con enlaces. Así llegan a la nube y a otras máquinas. `spec-plan` y `proyecto-nuevo` siguen con enlaces hasta probarlo |
| 9 dic 2026 | **Criterios comprobables por el agente** en `delegar`: lo que solo puede comprobar una persona va en una lista aparte de verificación humana tras la PR, que el juez no juzga y la PR copia. Sale de la prueba del juez sobre S-3 de `agente-empleo-claude` (O2) |
| 9 dic 2026 | **delegar reescrita** como contrato + juez sobre Claude Code como harness: se lanza con una sesión de la app (o en la nube), el CI lo vigila Auto-fix y los bugs `/code-review`. Del artículo de verificación del equipo de Claude Code (tema 9): los criterios los fija y aprueba mi sesión y el agente no puede cambiarlos; verificación con ejecución real (skill `verify` del repo) y lo barato primero; regla de tests inestables; la PR declara cómo se verificó; el juez solo mira criterios y alcance y lee spec y `REVIEW.md` de la base. Versión anterior en el tag `antes-de-retirar-tarea` |
| 9 dic 2026 | Carpeta versionada en el repo privado `metodologia-trabajo` (tag `antes-de-retirar-tarea` con el estado previo). **Retirada la pieza `tarea`**: Claude Code ya da sesiones en paralelo con su worktree (app o `claude --worktree`) y `.worktreeinclude`, y en el trabajo se usa Copilot, así que su única aportación propia (MR en draft en GitLab) ya no se usa. Fuera también `TASK.md`, la regla de `~/.claude/CLAUDE.md`, la línea de `~/.zshrc`, el modo GitLab de `delegar` y la preparación para `tarea` en `proyecto-nuevo`. Borrada `.archivo/` (está en el historial) |
| 14 dic 2026 | **Nube, aprendido en la primera delegación real** (S-1 de `web-eboratronica`): la app de Claude en GitHub tiene acceso a todos los repos, así que por repo solo hay que añadirlo al entorno `delegar` junto a `metodologia-trabajo`. El script de preparación debe fallar si falta el plugin: la sesión delegada lo reescribió para saltárselo y trabajó sin skill ni juez. Plan B: juez desde el Mac antes del merge. Actualizados `GUIA.md`, `delegar/Readme.md` y `proyecto-nuevo` |
| 14 dic 2026 | **Corrección: dos repos al crear la sesión.** La sesión en la nube solo clona los repos elegidos al crearla; la lista del entorno no se suma. Para delegar: entorno `delegar` + repo de trabajo + `metodologia-trabajo`, desde *New session → Cloud* (probado, funciona). No hay que añadir cada repo al entorno. `delegar` prohíbe modificar el entorno: dos sesiones reescribieron el script y una abrió dominios de red |
| 14 dic 2026 | **Manda sobre las dos filas anteriores: basta el repo de trabajo.** `metodologia-trabajo` pasa a **público** y el script del entorno `delegar` lo clona si la sesión no lo trae, instala el plugin y falla si no puede. Así se delega con solo el repo de trabajo, también desde otra sesión en la nube (herramienta de sesiones, que solo admite un repo). Probado: sesión con solo `web-eboratronica`, `delegar` carga y el juez da APROBADO. `delegar` abre la PR en draft con `gh api` (REST): `gh pr create` usa GraphQL, bloqueado en la nube |
| 14 dic 2026 | **Ramas de delegaciones descartadas.** Las sesiones en la nube no pueden borrar ramas (el proxy lo bloquea por API y por `git push --delete`). La plantilla trae el workflow `borrar-rama-delegada`: al cerrar sin fusionar una PR de rama `delegada/…`, GitHub la borra. Las fusionadas ya se borraban con `--delete-branch-on-merge`. Añadido también a `web-eboratronica` |
| 20 dic 2026 | **Verificación sin CI** (de la comparativa con `claude-code-best-practice`, `analisis/`): mis proyectos personales no tienen CI de tests, así que `delegar` ejecuta **siempre** el cambio (receta del proyecto, `/run` o `/verify`) y pasa `/simplify`; el juez exige **evidencia ejecutada** en los criterios de comportamiento; `proyecto-nuevo` crea la receta de arranque `.claude/skills/run-<nombre>/` (o una `F-n` si aún no hay qué ejecutar); `spec-plan` admite criterios comprobados con la receta. Arreglada la cabecera YAML de `spec-plan` (la `description` sin comillas no cargaba). La versión del trabajo (Copilot, L0–L3) se separa al repo `metodologia-trabajo-havas` |
| 20 dic 2026 | **Test de cabeceras** (`tests/test_cabeceras.py` + workflow `cabeceras`): comprueba en cada push y PR que la cabecera YAML de cada skill y agente se lee, con `name` y `description` válidos, y que `plugin.json` y `marketplace.json` apuntan a ficheros que existen. Sale del error de `spec-plan`, que no cargaba sin avisar. Local: `python -m pytest -q tests` (pytest + pyyaml) |
| 20 dic 2026 | **Guardia de delegar** (hook `PreToolUse` del plugin, `hooks/guardia.py`): en sesiones con la marca `metodologia-delegada` (la crea `delegar` en su §0) bloquea cambiar specs fuera de *Verification*, tocar CI / `.claude/` / `REVIEW.md` / `~/.claude`, push a la base o a `main`, push forzado, mergear, cambiar el entorno de la nube y tocar la marca. Sin marca no hace nada. 49 tests en `tests/test_guardia.py` y probada con Claude Code real. El workflow pasa a llamarse `tests`. Plugin 0.3.0 |
| 20 dic 2026 | **Plugin completo** (0.4.0): `spec-plan` y `proyecto-nuevo` pasan al plugin (adiós a los enlaces en `~/.claude/skills/`) y citan la plantilla con `${CLAUDE_PLUGIN_ROOT}` en vez de la carpeta del Mac, así que funcionan también en la nube. Skill nueva **`encargo`**: la regla "delega esto" de `~/.claude/CLAUDE.md` pasa a skill (comprueba criterios, redacta, espera mi OK y lanza en la app o con `create_session` y el entorno `delegar`); versión sin niveles de la del trabajo. Tests: ninguna skill del plugin cita la carpeta del Mac y toda ruta `${CLAUDE_PLUGIN_ROOT}/…` existe |
