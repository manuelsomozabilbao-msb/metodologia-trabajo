# Guía rápida: qué tengo y cómo lo uso

La chuleta para **no olvidar** lo que hay montado. Todo se invoca hablando con Claude con
naturalidad, salvo `tarea`, que es un comando de terminal. El detalle técnico de cada pieza
está en [`README.md`](README.md) y en la carpeta de cada una.

**Estado:** ✅ probado en uso real · 🧪 probado en pruebas · 📝 borrador sin validar.

---

## 1. Según lo que quiero hacer

| Quiero… | Le digo a Claude / ejecuto | Pieza | Estado |
|---|---|---|---|
| **Empezar un proyecto nuevo** (desde cero o a partir de otro repo) | "Empezamos el proyecto X" (· "…a partir de <repo>") | `proyecto-nuevo` | ✅ (desde repo existente, piloto F-2) |
| Ponerle seguimiento a un proyecto que ya existe | "Define la estructura de tracking" / "monta el tracking" | tracking | 🧪 |
| **Definir algo antes de construirlo** (varias piezas, alcance difuso, o lo voy a delegar) | "Baja esto a plan y specs" / "haz una spec de…" / "planifica esto" | `spec-plan` | 🧪 |
| Aprobar, verificar o cerrar un plan o una spec | "Aprueba la S-3" / "verifica la S-3" / "cierra el P-1" | `spec-plan` | 🧪 |
| **Trabajar en una tarea aislada** (en paralelo con otras) | `tarea nueva <rama>` | tarea | 🧪 |
| Trabajar una spec concreta en su tarea | `tarea nueva <rama>` y poner `Spec: S-n` en `TASK.md` | tarea + spec-plan | 🧪 |
| Ver qué tareas tengo abiertas y en qué estado | `tarea lista` | tarea | 🧪 |
| Retomar una tarea (con su conversación) | `tarea abrir <rama>` | tarea | 🧪 |
| Subir el trabajo / abrir la MR o PR en draft | `tarea push` | tarea | 🧪 (GitHub) |
| Traer lo último de la rama base | `tarea sync` (y después `tarea push`) | tarea | 🧪 |
| Cerrar una tarea ya mergeada | `tarea cerrar` | tarea | 🧪 |
| **Que un agente haga una tarea solo** hasta dejarme una PR | "Delega esto" (en una sesión: lanza una sesión de la app con su worktree) · GitLab: `tarea delegar <rama> @encargo.md` | `delegar` + `juez` | 📝 |
| Que alguien revise una rama contra sus criterios | "Juzga esta rama contra sus criterios" | `juez` | 📝 |
| Delegar con el portátil cerrado (solo GitHub) | "Delega esto en la nube" · o claude.ai/code / app móvil: `/delegar <encargo>` | nube | 🧪 (conexión) · 📝 (ciclo) |
| Vigilar el CI y los comentarios de una PR | Auto-fix en la app · `/steward` | Claude Code | — |
| Buscar bugs en un diff | `/code-review` | Claude Code | — |
| Manejar desde el móvil una sesión de mi Mac | `/remote-control` en la sesión | Claude Code | — |
| Ver las sesiones en segundo plano | Barra lateral de la app · `claude agents` (las de `tarea delegar`) | Claude Code | — |

## 2. El recorrido normal de un proyecto

```
"Empezamos el proyecto X"          → carpeta + repo GitHub privado + tracking + CI verde + listo para tarea
        │
        ▼
¿La necesidad está clara y es pequeña? ── sí ──▶ código directo (en la sesión o con tarea nueva)
        │ no
        ▼
"Baja esto a plan y specs"         → P-n con specs S-n (criterios comprobables) en docs/tracking/SPECS.md
"Aprueba el P-n"
        │
        ▼  por cada S-n:
tarea nueva feat/x  (Spec: S-n)    → trabajo con Claude en su worktree          ┐ o bien
"Delega la S-n"                    → un agente la hace solo + juez (📝)          ┘
        │
        ▼
tarea push → MR/PR draft → CI → reviso y mergeo YO → tarea cerrar
        │
        ▼
"Verifica / cierra la S-n"         → lo que dura pasa a docs/, la spec se cierra
```

## 3. Cada pieza en una línea

### `proyecto-nuevo` (skill) ✅
"Empezamos el proyecto X". Pregunta nombre, descripción y **ubicación** (propone según ámbito).
Crea la carpeta, el **repo privado** en GitHub, la rama **`main`** como base de `tarea`, borrar
rama al mergear y el **tracking** con su CI. No da el proyecto por creado hasta ver el CI en verde.
Recuerda añadir el repo a la app de Claude si quiero delegar en la nube.
Variante **desde un repo existente** (p. ej. un framework): copia privada con `upstream` sin push,
conserva su rama por defecto y fusiona el tracking respetando sus reglas y su CI.

### tracking (plantilla en el repo) 🧪
El seguimiento del proyecto vive **en el propio repo**, en `docs/tracking/`:

| ID | Qué es | Fichero |
|---|---|---|
| `T-n` | Decisión **abierta** | `OPEN_TOPICS.md` |
| `ADR-NNNN` | Decisión **tomada** (de arquitectura) | `docs/architecture/decisions/` |
| `F-n` | **Acción** pendiente que espera a alguien | `FOLLOW_UPS.md` |
| `P-n` / `S-n` | **Plan** / **spec** en construcción | `SPECS.md` |

Los IDs nunca se reutilizan. El CI (`docs-check`) falla si un enlace se rompe, un ID se repite o
algo generado está desfasado. Claude lo **propone** en proyectos que no lo tienen y lo **monta**
cuando se lo pido.

### `spec-plan` (skill) 🧪
Para lo que hay que **definir antes de construir**. Estados de un plan o spec:
`DRAFT` → (yo apruebo) `APPROVED` → `IN PROGRESS` → `VERIFIED` → `CLOSED` (o `DROPPED`).
Cada spec lleva **criterios de aceptación comprobables** y un *fuera de alcance*. Lo pequeño o
bien entendido **no** pasa por aquí: va directo al código.

### `tarea` (comando de terminal) 🧪
Una tarea = un worktree = una rama = una conversación = una MR/PR.

| Comando | Qué hace |
|---|---|
| `tarea nueva <rama> [base]` | Worktree en `.worktrees/`, rama desde `origin/<base>`, `TASK.md` y abre Claude |
| `tarea abrir [tarea]` | Entra y retoma la conversación |
| `tarea lista` | Tareas abiertas: cambios, push pendiente, última sesión, estado |
| `tarea push [tarea]` | Sube; el primero abre la **PR draft (GitHub)** o **MR draft (GitLab)** |
| `tarea sync [tarea]` | Rebase desde la base (luego `tarea push` sube con `--force-with-lease`) |
| `tarea cerrar [tarea]` | Comprueba que todo está subido, archiva `TASK.md` y borra el worktree |
| `tarea delegar <rama> "…" \| @archivo \| S-n` | Crea la tarea y la lanza a un agente en segundo plano (📝) |
| `tarea ayuda` | La ayuda |

Por repo: `git config tarea.base <rama>` si la base no es la rama por defecto del remoto.
Opcionales: `.worktreeinclude` (ficheros ignorados que copiar, por defecto `.env`) y
`.tarea-setup.sh` (instalar dependencias en cada worktree).
Dentro de una tarea, Claude lee `TASK.md` primero y lo mantiene al día.

### `delegar` + `juez` (skill + subagente) 📝
**Reescrita el 9 dic, sin validar.** Ya no orquesta: Claude Code hace de harness (sesiones con
worktree, nube, Auto-fix, `/code-review`) y `delegar` es **el contrato** del encargo + el juez.
Cuando digo "delega esto", la sesión redacta el encargo con 3–7 criterios, **me lo enseña y
espera mi OK**, y lo lanza (sesión de la app, nube o `tarea delegar` en GitLab). El agente
**no puede escribir ni cambiar los criterios**: si están mal, se bloquea. Ciclo: código →
tests → ejecución real (`verify`) → `/code-review` → juez de criterios y alcance (máx. 3
rondas) → PR draft con su verificación → yo apruebo. Versión anterior en `.archivo/`.

## 4. Lo que hay instalado en el Mac

| Qué | Dónde |
|---|---|
| Fuente de todo | `~/Documents/src/Metodologia_Trabajo/` (esta carpeta) |
| Reglas para Claude | `~/.claude/CLAUDE.md` (sección *Mi metodología de trabajo* y *Tareas en worktrees*) |
| Skills | `~/.claude/skills/` → `spec-plan`, `proyecto-nuevo`, `delegar` (enlaces a esta carpeta) |
| Subagente juez | `~/.claude/agents/juez.md` (enlace) |
| Comando `tarea` | `~/.zshrc` carga `tarea/tareas.zsh` |
| GitHub | `gh` autenticado (cuenta `manuelsomozabilbao-msb`), git por HTTPS, identidad noreply |
| Nube | App de Claude en GitHub con acceso a repos elegidos (github.com/settings/installations) |
| Repo de pruebas | `tarea-sandbox` (privado) |
| Tests de tracking en local | Python 3.13 + pytest |

**Otras skills instaladas** (no son de la metodología): `html`, `html-plan`, `html-diagram`
(páginas HTML, planes y diagramas), `find-skills` (buscar skills), `synced`.

## 5. Dónde está lo pendiente

- Mis acciones y el punto actual del learning path: [`../FOLLOW_UPS.md`](../FOLLOW_UPS.md) (F-1, F-2…).
- Pendientes de la puesta en marcha de `tarea`: [`tarea/pendientes.md`](tarea/pendientes.md).
- Fases de la delegación (O1–O9): `../path learning/CICD_Avanzado/03_orquestador_local/investigacion_orquestador_juez.md` (pensadas para la orquestación propia; tras el 9 dic se reducen a validar el contrato y el juez, ver tema 9).
- Verificación (skill `verify`, `REVIEW.md`, hooks): `../path learning/Verificacion_Codigo/seguimiento_verificacion_codigo.md`.

> **Mantener al día:** cada vez que se añada o cambie una pieza, se actualiza esta guía y el
> registro de cambios de `README.md`.
