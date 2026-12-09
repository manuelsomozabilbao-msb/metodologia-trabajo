# Metodología: varias tareas en paralelo con Claude Code

**Principio:** el orquestador eres tú. Cada tarea vive aislada y tú decides qué avanza, cuándo y cómo se integra.

> **Una tarea = un worktree = una rama de GitLab = una conversación de Claude Code = una MR**

## Por qué así y no con un agente orquestador

- Las tareas no suelen estar bien definidas al principio: se concretan conversando. Un orquestador solo vería un brief resumido; tú tienes el contexto completo.
- Mantienes la gobernabilidad: ves y diriges cada conversación.
- Los subagentes siguen siendo útiles **dentro** de una tarea para trabajo acotado (investigar el código, escribir tests), sin perder el control.

## Estructura

```
mi-proyecto/                         ← VS Code abierto aquí, en la rama base (dev)
  .worktrees/                        ← ignorada en local (.git/info/exclude)
    feature-123-login/               → rama feature/123-login → terminal 1 → MR draft
      TASK.md                        ← contexto y seguimiento de la tarea (fuera de git)
    fix-fechas/                      → rama fix/fechas        → terminal 2 → MR draft
    .archivo/                        ← TASK.md de las tareas cerradas
```

- Cada worktree es una carpeta con su propia rama; todos comparten el mismo historial git.
- Claude Code guarda la conversación por carpeta, así que cada tarea tiene la suya y se retoma con `claude --continue`.
- Nada de esto se commitea: los worktrees y `TASK.md` se ignoran en `.git/info/exclude`, sin tocar el `.gitignore` del proyecto.

## Flujo de ramas y entornos

```
feature/* , fix/*  ──MR──▶  dev  ──▶  pre  ──▶  pro
   (tareas)                  └──── promoción entre entornos (fuera de esta metodología)
```

Las tareas salen de `origin/dev` y vuelven a `dev` por MR. El pipeline de GitLab CI pasa los tests en cada push. *(Pendiente de confirmar con el repo real.)*

## Instalación (una vez por máquina)

### Windows — PowerShell (uso principal)

Copia esta carpeta a una ruta fija (por ejemplo `C:\herramientas\metodologia-tareas\`) y añade a `$PROFILE` (`Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1`):

```powershell
. "C:\herramientas\metodologia-tareas\tareas.ps1"
```

Si el perfil no carga por política de ejecución:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Requiere git 2.31 o posterior.

### Mac — zsh

Copia esta carpeta a una ruta fija y añade a `~/.zshrc` (ajustando la ruta):

```bash
source "$HOME/Documents/src/Metodologia_Trabajo/tarea/tareas.zsh"
```

Requiere zsh y git 2.31 o posterior.

---

Ver `pendientes.md` para el resto de la puesta en marcha.

Y añade el contenido de `CLAUDE-tareas.md` a `~/.claude/CLAUDE.md`, para que cualquier sesión que arranque en una tarea lea y mantenga su `TASK.md`.

## Preparación (una vez por repositorio)

```bash
git config tarea.base dev          # rama base de las tareas
```

Opcional:
- `.worktreeinclude`: archivos ignorados por git que cada worktree necesita (un patrón por línea). Por defecto se copian `.env` y `.env.local`.
- `.tarea-setup.sh` (ejecutable): se lanza dentro de cada worktree nuevo, por ejemplo `npm ci` o `uv sync`.

## Ciclo de una tarea

| Paso | Comando | Qué hace |
|---|---|---|
| Empezar | `tarea nueva feature/123-login` | fetch, crea worktree y rama desde `origin/dev`, copia `.env`, genera `TASK.md` y abre Claude |
| Trabajar | *(conversación con Claude)* | Claude trabaja en el worktree, commitea y actualiza `TASK.md` |
| Primer push | `tarea push` | Sube la rama, **crea la MR en draft** hacia `dev` y escribe la URL en `TASK.md`; el CI arranca |
| Retomar | `tarea abrir feature/123-login` | Entra en la carpeta y continúa la misma conversación |
| Seguimiento | `tarea lista` | Todas las tareas abiertas: cambios, commits por subir/bajar y estado |
| Actualizar rama | `tarea sync` | Rebase desde `origin/dev` para incorporar cambios de la rama base. El siguiente `tarea push` sube la rama reescrita con `--force-with-lease` |
| Terminar | `tarea cerrar` | Comprueba que todo está commiteado y subido, archiva `TASK.md` y borra el worktree (la rama y la MR se quedan) |

Se abre una terminal de VS Code por tarea. El nombre de la tarea puede ser el de la rama o el de la carpeta; si se omite, se usa la del directorio actual.

### Seguimiento

- **Local:** `tarea lista` y el `TASK.md` de cada tarea.
- **GitLab:** la lista de MRs en draft es el tablero de tareas en curso, con su pipeline. Abrir la MR pronto (en el primer push) es parte del método.

## Reglas

1. Una tarea, una rama, una conversación. No se cambia de rama dentro de un worktree.
2. La carpeta raíz se queda en la rama base. Las tareas no se tocan desde ahí.
3. Si dos tareas van a tocar los mismos archivos, no van en paralelo: se secuencian o se fusionan en una.
4. `TASK.md` es la memoria de la tarea: lo que no está ahí se pierde al compactar la conversación o al retomarla días después.
5. Una tarea se cierra con todo commiteado y subido; `tarea cerrar` lo comprueba.
6. Antes de mergear, actualiza la rama con la base (`git fetch && git rebase origin/dev` o merge, según la convención del equipo) y espera a que el CI esté en verde.

## Problemas habituales

| Síntoma | Causa | Solución |
|---|---|---|
| `fatal: '...' is already checked out` | La rama está abierta en otro worktree o en la raíz | `git worktree list` para ver dónde |
| La app no arranca en el worktree | Faltan `.env` o dependencias | `.worktreeinclude` y `.tarea-setup.sh` |
| Dos servidores de desarrollo chocan | Mismo puerto | Puerto distinto por tarea (variable en el `.env` del worktree) |
| La búsqueda de VS Code o los tests ven código duplicado | Escanean `.worktrees/` | Excluir `.worktrees` en la configuración de la herramienta |
| `tarea push` no crea la MR | El servidor no acepta push options o no hay commits respecto a la base | Crear la MR desde la URL que imprime GitLab en el push |
| `tarea push` se para con "origin tiene commits que no están en local" | Alguien más ha subido commits a la rama de la tarea | Revisarlos con `git log HEAD..@{u}` e integrarlos (`git pull --rebase`) antes de volver a subir |

