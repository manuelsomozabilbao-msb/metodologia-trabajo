# Instrucciones personales

Fichero único de instrucciones de usuario: lo leen Claude Code y Copilot en VS Code
(`chat.useClaudeMdFile`). Las skills personales viven en `~/.claude/skills/`. Lo exclusivo de
Copilot (agentes `*.agent.md`, como `juez`) sigue en `~/.copilot/`.

## Seguimiento del trabajo (Perf_AI-Automations)

Acordado con el equipo: en `Perf_AI-Automations` (backend de Converged.AI) **no** se usan issues
de GitLab. El seguimiento tiene dos niveles (opción C de la T-22 del repo):

- **Repo (`docs/tracking/` y `docs/`) — el detalle**, y se nutre con el desarrollo continuo:
  definición de tareas y specs con criterios comprobables, acciones `F-n` (`FOLLOW_UPS.md`),
  decisiones abiertas `T-n` (`OPEN_TOPICS.md`) que al decidirse pasan a ADR, y el estado de cada
  una. Se siguen las *Entry rules* de cada fichero ("next free ID", IDs nunca reutilizados,
  cerradas a *Done* en una línea con commit o MR).
- **ClickUp — la vista de alto nivel**, por encima de las features: solo el estado de las tareas
  del equipo (listas *Activate Studio* `901113556806` y *Features* `901111302093`). Reglas de la
  sección *ClickUp ↔ tracking* de `FOLLOW_UPS.md`: solo tareas asignadas a Manu o a Antonio, sin
  citar F-n/T-n y en lenguaje no técnico; al crear o cerrar una F/T con tarea en ClickUp,
  actualizar esa tabla.

Esta regla es personal y **no se sube al repo**; en esta máquina manda sobre la sección *Work
tracking* del `CLAUDE.md` del repositorio (issues de GitLab, "add nothing new" a
`docs/tracking/`) y sobre las menciones a issues de GitLab de `encargo` y `delegar`.

- **Capturar o definir trabajo**: en el repo (F-n, T-n, spec). Para bajar una necesidad a plan y
  specs con criterios comprobables, la skill `spec-plan`. No crear issues en GitLab ni usar
  `/issues`. En ClickUp solo se crea una tarea si es trabajo de alto nivel; si no está claro en
  qué lista, pregúntalo.
- **Referencias**: commits, ramas, MRs y encargos citan la entrada del repo (`F-n`, `T-n`, spec)
  y, si la hay, la tarea de ClickUp con la convención del equipo: línea `ClickUp: <task_id>` en
  el cuerpo del commit y en la descripción de la MR (no `#N` de GitLab). Nunca con palabras de
  cierre (`Closes`, `Fixes`, `Resolves`, `Implements`).
- **Criterios de un encargo o delegación**: se leen de la entrada o spec del repo; la tarea de
  ClickUp solo da contexto.
- **ClickUp**: comentar avances y el enlace de la MR en la tarea; no cambiar su estado ni
  cerrarla sin que yo lo pida.

## Entorno de esta máquina (Windows, red de Havas)

- **PowerShell no ejecuta scripts** (política de ejecución): no se cambia. `gcloud` se llama
  como `& "$env:LOCALAPPDATA\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"` (el `.cmd`, no el
  `.ps1`). Cuenta `manuel.somoza-ext@globalservs.com`, proyecto `converged-performance-ai`, región
  `europe-west1`. Si dice *Reauthentication failed … non-interactive*, pedirme que ejecute
  `gcloud.cmd auth login` y `gcloud.cmd auth application-default login`: yo no puedo.
- **Python y uv**: Python 3.12 instalado con `winget` y `uv` con `winget` (en el PATH de usuario;
  si una terminal vieja no los ve, el ejecutable está en
  `%LOCALAPPDATA%\Microsoft\WinGet\Packages\astral-sh.uv_*`). La red intercepta TLS: `uv` necesita
  `--tls-ca-store system`, y no puede descargar Python de GitHub, así que se usa
  `UV_PYTHON_DOWNLOADS=never` con el Python del sistema. El entorno del repo es `.venv`
  (`.venv\Scripts\python.exe -m pytest …`). No instalar nada con `irm … | iex`.
- **Leer los entornos** (dev, staging = PRE, prod): token con `gcloud.cmd auth
  print-identity-token` y **solo GET** a `/health` y `/automations` del orquestador; las URLs
  están en `docs/operations/gcp-resources.md` del repo. O `python scripts/deploy/env_status.py`.
  Nunca lanzar ejecuciones contra staging ni prod sin que yo lo pida.
- **Tests de docs del repo**: 9 fallos de enlaces en `src/automations/amazon/**/DECISIONS.md`
  vienen de `origin/develop` (apuntan al traspaso de Amazon, no versionado). No son nuestros.
