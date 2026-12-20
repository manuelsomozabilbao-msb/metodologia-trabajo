# Guía rápida: qué tengo y cómo lo uso

La chuleta para **no olvidar** lo que hay montado. Todo se invoca hablando con Claude con
naturalidad desde la app de Claude Code. El detalle técnico de cada pieza está en
[`README.md`](README.md) y en la carpeta de cada una.

**Estado:** ✅ probado en uso real · 🧪 probado en pruebas · 📝 borrador sin validar.

---

## 1. Según lo que quiero hacer

| Quiero… | Le digo a Claude / hago | Pieza | Estado |
|---|---|---|---|
| **Empezar un proyecto nuevo** (desde cero o a partir de otro repo) | "Empezamos el proyecto X" (· "…a partir de <repo>") | `proyecto-nuevo` | ✅ (desde repo existente, piloto F-2) |
| Ponerle seguimiento a un proyecto que ya existe | "Define la estructura de tracking" / "monta el tracking" | tracking | ✅ (piloto F-2) |
| **Definir algo antes de construirlo** (varias piezas, alcance difuso, o lo voy a delegar) | "Baja esto a plan y specs" / "haz una spec de…" / "planifica esto" | `spec-plan` | ✅ (P-1 del piloto) |
| Aprobar, verificar o cerrar un plan o una spec | "Aprueba la S-3" / "verifica la S-3" / "cierra el P-1" | `spec-plan` | 🧪 |
| **Trabajar en paralelo**, cada cosa en su rama | Sesión nueva en la app con worktree · terminal: `claude --worktree <nombre>` | Claude Code | — |
| Trabajar una spec concreta | En esa sesión: "trabaja la S-n" | spec-plan + Claude Code | 🧪 |
| **Que un agente haga una tarea solo** hasta dejarme una PR | "Delega esto" / "delega la S-n" (la skill `encargo` lo redacta, espera mi OK y lanza la sesión, en la app o en la nube) | `encargo` + `delegar` + `juez` | 📝 |
| Delegar con el portátil cerrado | claude.ai/code / app móvil: *New session → Cloud*, entorno `delegar`, el repo de trabajo, mensaje `/metodologia:delegar <encargo>`. También desde otra sesión en la nube (herramienta de sesiones) | `delegar` + nube | ✅ (conexión, 14 dic) · 📝 (ciclo) |
| Que alguien revise una rama contra sus criterios | "Juzga esta rama contra sus criterios" | `juez` | 📝 |
| Buscar bugs en un diff | `/code-review` | Claude Code | — |
| Vigilar el CI y los comentarios de una PR | Auto-fix en la app · `/steward` | Claude Code | — |
| Ver y retomar sesiones | Barra lateral de la app | Claude Code | — |
| Manejar desde el móvil una sesión del Mac | `/remote-control` en la sesión | Claude Code | — |

## 2. El recorrido normal de un proyecto

```
"Empezamos el proyecto X"          → carpeta + repo GitHub privado + tracking + CI verde
        │
        ▼
¿La necesidad está clara y es pequeña? ── sí ──▶ código directo (en la sesión, rama + PR)
        │ no
        ▼
"Baja esto a plan y specs"         → P-n con specs S-n (criterios comprobables) en docs/tracking/SPECS.md
"Aprueba el P-n"
        │
        ▼  por cada S-n:
sesión con worktree: "trabaja la S-n"   → trabajo con Claude en su rama       ┐ o bien
"Delega la S-n"                         → un agente la hace solo + juez (📝)   ┘
        │
        ▼
PR draft → CI (Auto-fix) → reviso y mergeo YO
        │
        ▼
"Verifica / cierra la S-n"         → lo que dura pasa a docs/, la spec se cierra
```

## 3. Cada pieza en una línea

### `proyecto-nuevo` (skill) ✅
"Empezamos el proyecto X". Pregunta nombre, descripción y **ubicación** (propone según ámbito).
Crea la carpeta, el **repo privado** en GitHub con rama **`main`**, borrar rama al mergear, un
`.worktreeinclude` si hay `.env`, la **receta de arranque** (`.claude/skills/run-<nombre>/`,
para que `/run`, `/verify` y `delegar` sepan ejecutarlo) y el **tracking** con su CI. No da el
proyecto por creado hasta ver el CI en verde. Para delegar en la nube no hay que configurar nada por repo: al crear
la sesión se elige el entorno `delegar` y el repo de trabajo (ver *Nube* abajo).
Variante **desde un repo existente** (p. ej. un framework): copia privada con `upstream` sin push,
conserva su rama por defecto y fusiona el tracking respetando sus reglas y su CI.

### tracking (plantilla en el repo) ✅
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

### `spec-plan` (skill) ✅
Para lo que hay que **definir antes de construir**. Estados de un plan o spec:
`DRAFT` → (yo apruebo) `APPROVED` → `IN PROGRESS` → `VERIFIED` → `CLOSED` (o `DROPPED`).
Cada spec lleva **criterios de aceptación comprobables** y un *fuera de alcance*. Lo pequeño o
bien entendido **no** pasa por aquí: va directo al código.

### Trabajo en paralelo (Claude Code; antes, la pieza `tarea`)
Una sesión = un worktree = una rama = una PR. Desde la app: sesión nueva con worktree. Desde la
terminal: `claude --worktree <nombre>`. Lo ignorado por git que haga falta en cada worktree
(`.env`…) va en un `.worktreeinclude` en la raíz del repo, con la sintaxis de `.gitignore`.
Para un cambio puntual en la sesión en curso basta una rama normal, sin worktree.
`tarea` se retiró el 9 dic: su código está en el tag `antes-de-retirar-tarea`.

### `delegar` + `juez` (plugin `metodologia`: skill + subagente) 📝
**Reescrita el 9 dic; juez probado a mano (O2), sin delegaciones reales aún.** Claude Code hace de harness (sesiones con worktree, nube,
Auto-fix, `/code-review`) y `delegar` es **el contrato** del encargo + el juez. Cuando digo
"delega esto", la skill **`encargo`** redacta el encargo con 3–7 criterios, **me lo enseña y espera mi OK**,
y lo lanza (sesión de la app o nube). El agente **no puede escribir ni cambiar los criterios**:
si están mal, se bloquea. Cada criterio lo tiene que poder comprobar el agente; lo que solo
puedo comprobar yo va en una lista aparte de **verificación humana tras la PR**. Ciclo: código → tests (si los hay) → **ejecución real siempre** (receta del proyecto,
`/run` o `/verify`) → `/code-review` → `/simplify` → juez de criterios y alcance, que exige
evidencia ejecutada (máx. 3 rondas) → PR draft con su verificación → yo apruebo. Sin CI de
tests en mis proyectos, ejecutar el cambio y el juez son la única red.
Lo prohibido (cambiar criterios, tocar CI o configuración, push a la base, mergear, cambiar el
entorno) lo bloquea una **guardia** (hook del plugin) en cuanto la sesión lleva la marca de
delegación; ver `delegar/Readme.md`.

## 4. Lo que hay instalado en el Mac

| Qué | Dónde |
|---|---|
| Fuente de todo | `~/Documents/src/Metodologia_Trabajo/` (esta carpeta), repo **público** `metodologia-trabajo` en GitHub (tiene que seguir público: el entorno `delegar` lo clona sin credenciales) |
| Reglas para Claude | `~/.claude/CLAUDE.md` (sección *Mi metodología de trabajo*) |
| Plugin `metodologia` | **Todo**: `proyecto-nuevo`, `spec-plan`, `encargo`, `delegar`, el juez, la guardia y la plantilla de tracking, desde el marketplace `metodologia-trabajo` (este repo): `/metodologia:spec-plan`, `/metodologia:delegar`, `metodologia:juez`… También en la nube (entorno `delegar`). Sin enlaces en `~/.claude/skills/`. Actualizar: `claude plugin marketplace update metodologia-trabajo` y `claude plugin update metodologia@metodologia-trabajo` |
| GitHub | `gh` autenticado (cuenta `manuelsomozabilbao-msb`), git por HTTPS, identidad noreply |
| Nube | App de Claude en GitHub con acceso a **todos** los repos (github.com/settings/installations): no hay que dar acceso repo a repo. Para delegar: entorno `delegar` (sin secretos) y **solo el repo de trabajo**, desde *New session → Cloud* o desde otra sesión en la nube. Su script clona `metodologia-trabajo` (público) si la sesión no lo trae, instala el plugin y **falla** si no puede (ver `delegar/Readme.md`). Si una delegación se hizo sin juez, se le pasa `metodologia:juez` desde el Mac antes del merge |
| Repo de pruebas | `tarea-sandbox` (privado) |
| Tests de tracking en local | Python 3.13 + pytest |
| Tests de este repo | `python -m pytest -q tests` (pytest + pyyaml): cabeceras de skills y agentes, y la guardia. También en GitHub Actions (`tests`) en cada push y PR |

**Otras skills instaladas** (no son de la metodología): `html`, `html-plan`, `html-diagram`
(páginas HTML, planes y diagramas), `find-skills` (buscar skills), `synced`.

## 5. Dónde está lo pendiente

- Mis acciones y el punto actual del learning path: [`../FOLLOW_UPS.md`](../FOLLOW_UPS.md) (F-1, F-2…).
- Validar `delegar` en tareas reales (fases O1–O9 reducidas): `../path learning/CICD_Avanzado/03_orquestador_local/investigacion_orquestador_juez.md` y tema 9.
- Verificación (skill `verify`, `REVIEW.md`, hooks): `../path learning/Verificacion_Codigo/seguimiento_verificacion_codigo.md`.

> **Mantener al día:** cada vez que se añada o cambie una pieza, se actualiza esta guía y el
> registro de cambios de `README.md`, y se pasa `python -m pytest -q tests`.
