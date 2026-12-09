# Metodología de trabajo

> **¿Qué tengo y cómo lo uso?** → [`GUIA.md`](GUIA.md), la guía rápida para no olvidar nada.

Mi forma de trabajar con Claude Code en cualquier proyecto. Son cuatro piezas: las tres primeras son **independientes**
(cada una sirve sola y se conectan solo mediante enlaces opcionales) y la cuarta, delegar, se
apoya en ellas. Esta carpeta es la **fuente
única**: lo instalado en la máquina apunta aquí, así que una mejora llega a todos los proyectos
sin copiar nada.

| Pieza | Qué resuelve | Qué es | Dónde se instala | Qué la activa |
|---|---|---|---|---|
| [`tarea/`](tarea/Readme.md) | Varias tareas en paralelo, aisladas: una tarea = un worktree = una rama = una conversación = una MR | Comando de shell `tarea` + instrucciones para Claude | **Máquina**: `tareas.zsh` en `~/.zshrc`; `CLAUDE-tareas.md` en `~/.claude/CLAUDE.md`. Por repo: `git config tarea.base` | Que exista `TASK.md` en la carpeta |
| [`tracking/`](tracking/LEEME.md) | El conocimiento y el trabajo pendiente del proyecto: docs, decisiones (T), acciones (F), ADRs, specs (P/S) y su CI | Plantilla de ficheros del repositorio | **Repositorio**: se copia la plantilla (tiene que estar ahí porque la CI corre ahí) | Que el repositorio lo lleve; su `CLAUDE.md` enruta. Se monta cuando lo pido; si un proyecto no lo tiene, Claude lo propone (regla en `~/.claude/CLAUDE.md`) |
| [`spec-plan/`](spec-plan/SKILL.md) | Bajar una necesidad a plan (`P-n`) y specs (`S-n`) con criterios comprobables, y llevarlas hasta cerrarlas | Skill de Claude Code | **Usuario**: `~/.claude/skills/spec-plan` → enlace a esta carpeta | Invocarla. Solo cuando algo necesita definirse |
| [`delegar/`](delegar/Readme.md) | Que una tarea bien definida (o una spec) la haga un agente solo hasta una MR/PR en draft, revisada por un juez | Skill `/delegar` (el contrato del encargo) + subagente `juez`; el harness lo pone Claude Code | **Usuario**: `~/.claude/skills/delegar` y `~/.claude/agents/juez.md` → enlaces a esta carpeta. Para la nube, copia en el `.claude/` del repo | Decir "delega esto" en una sesión (lanza una sesión de la app), o `tarea delegar <rama> …` en GitLab |
| [`proyecto-nuevo/`](proyecto-nuevo/SKILL.md) | Arrancar un proyecto: carpeta + repo privado en GitHub + listo para `tarea` + tracking con CI en verde | Skill de Claude Code | **Usuario**: `~/.claude/skills/proyecto-nuevo` → enlace a esta carpeta | Decir "empezamos el proyecto X" |

## Cómo encajan

```
necesidad ──(¿hay que definirla?)──no──▶ código directamente (con o sin tarea)
     │ sí
     ▼
spec-plan: P-n → S-n  ──registra estado──▶  tracking: docs/tracking/SPECS.md (+ T, F, ADR)
     │                                              ▲
     ▼                                              │ lo que dura pasa a docs/ al cerrar
tarea nueva <rama>  (TASK.md: Spec: S-n)  ──MR──────┘ los ficheros de spec se borran
  o tarea delegar <rama> S-n  (agente solo + juez → MR/PR draft)
```

- **spec-plan depende de tracking** (escribe en `SPECS.md`); tracking no depende de nada.
- **tarea no depende de nada.** Si `TASK.md` lleva `Spec: S-n`, Claude trabaja contra esa spec y
  `tarea cerrar` recuerda actualizar su estado.
- En un proyecto con la arquitectura y la CI ya documentadas, una feature normal **no** usa
  spec-plan: tarea + las preguntas de *New work* del `docs/README.md` del proyecto.

## Instalación en una máquina nueva

```bash
M="$HOME/Documents/src/Metodologia_Trabajo"
# 1. tarea
echo "source \"$M/tarea/tareas.zsh\"" >> ~/.zshrc
cat "$M/tarea/CLAUDE-tareas.md" >> ~/.claude/CLAUDE.md
# 2. spec-plan
ln -s "$M/spec-plan" ~/.claude/skills/spec-plan
ln -s "$M/proyecto-nuevo" ~/.claude/skills/proyecto-nuevo
# 4. delegar
mkdir -p ~/.claude/agents
ln -s "$M/delegar" ~/.claude/skills/delegar
ln -s "$M/delegar/agents/juez.md" ~/.claude/agents/juez.md
# 3. tracking: nada en la máquina; se copia a cada repo (tracking/LEEME.md)
```

**GitHub** (para `tarea push` en repos de GitHub; GitLab no necesita nada): Homebrew →
`brew install gh` → `gh auth login -h github.com -p https -w -s workflow` → `gh auth setup-git`.
`tarea push` detecta la plataforma por la URL de `origin`: GitHub abre PR draft con `gh`,
cualquier otra se trata como GitLab (push options).

En Windows, `tarea/tareas.ps1` en `$PROFILE` (ver `tarea/Readme.md`).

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
| 9 dic 2026 | **delegar reescrita** como contrato + juez sobre Claude Code como harness: se lanza con una sesión de la app (o en la nube; `tarea delegar` queda para GitLab), el CI lo vigila Auto-fix y los bugs `/code-review`. Del artículo de verificación del equipo de Claude Code (tema 9): los criterios los fija y aprueba mi sesión y el agente no puede cambiarlos; verificación con ejecución real (skill `verify` del repo) y lo barato primero; regla de tests inestables; la PR declara cómo se verificó; el juez solo mira criterios y alcance y lee spec y `REVIEW.md` de la base. Versión anterior en `.archivo/delegar-2026-11-25/` |
