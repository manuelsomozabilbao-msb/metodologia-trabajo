# Pendientes

Lo que queda por hacer para poner en marcha la metodología en el ordenador de trabajo, con un repositorio real.

## 1. Instalar en Windows (ordenador principal)

- [ ] Copiar la carpeta `Metodologia_Trabajo/` entera (las tres piezas) a una ruta fija, por ejemplo `C:\herramientas\Metodologia_Trabajo\`.
- [ ] Comprobar la política de ejecución de PowerShell:
  ```powershell
  Get-ExecutionPolicy -Scope CurrentUser
  ```
  Si devuelve `Restricted` o `AllSigned`, cambiarla:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
  ```
- [ ] Añadir a `$PROFILE` (`Documents\WindowsPowerShell\Microsoft.PowerShell_profile.ps1`) y reabrir la terminal:
  ```powershell
  . "C:\herramientas\Metodologia_Trabajo\tarea\tareas.ps1"
  ```
- [ ] Comprobar que funciona: `tarea ayuda`.
- [ ] Comprobar que la versión de git es la 2.31 o posterior: `git --version`.
- [ ] Decidir si se añade el contenido de `CLAUDE-tareas.md` al `~/.claude/CLAUDE.md` global. Solo se activa en carpetas con `TASK.md`, así que no afecta a otros proyectos.

## 2. Instalar en Mac (uso ocasional)

- [x] Instalado en este Mac (18 nov 2026) desde `~/Documents/src/Metodologia_Trabajo/`: `tareas.zsh` en `~/.zshrc`, reglas en `~/.claude/CLAUDE.md` y skill `spec-plan` enlazada. Ver `../README.md` → *Instalación en una máquina nueva*.

## 3. Confirmar el flujo de ramas y entornos

- [ ] Confirmar que los tres entornos son `dev → pre → pro` y que las tareas salen de `dev` y vuelven a `dev` por MR. Se dio por hecho sin verificarlo.
- [ ] Fijar la rama base en el repo: `git config tarea.base dev` (o la que corresponda).
- [ ] Confirmar la convención para actualizar una rama con la base antes de mergear: rebase o merge (el script usa rebase en `tarea sync`).
- [ ] Confirmar la nomenclatura de ramas del equipo (`feature/…`, `fix/…`, con número de issue…).

## 4. Revisar el CI/CD de GitLab

- [ ] Comprobar en `.gitlab-ci.yml` (sección `workflow: rules`) que los pipelines se lanzan en las ramas de tarea o en las MRs, y no solo en `dev`/`pre`/`pro`. Si no, las MRs en draft no tendrán tests.
- [ ] Comprobar que los pipelines de varias tareas a la vez no se pisan (entornos de review, despliegues o recursos compartidos).
- [ ] Ver qué tests se pueden ejecutar en local de forma rápida, para indicárselo al agente en `TASK.md` o en el `CLAUDE.md` del proyecto.

## 5. Verificar la creación de la MR en draft

- [ ] Hacer un `tarea push` de prueba y comprobar en GitLab que se crea la MR en draft hacia la rama base y que la URL queda registrada en `TASK.md`.
- [ ] Si no la crea: revisar la versión de GitLab y si acepta push options. Alternativa: crear la MR desde la URL que GitLab imprime en el push, o instalar `glab` y adaptar `_Tarea-Push`.

## 6. Preparar el entorno de cada worktree

Cada worktree es una carpeta nueva: lo que está en `.gitignore` no viaja.

- [ ] Listar qué archivos ignorados necesita la aplicación para funcionar (`.env`, credenciales, configuraciones locales) y ponerlos en `.worktreeinclude` en la raíz del repo, un patrón por línea. Por defecto solo se copian `.env` y `.env.local`.
- [ ] Si hacen falta dependencias (`npm ci`, `uv sync`, `pip install`…), crear un `.tarea-setup.sh` ejecutable en la raíz del repo que las instale.
- [ ] Si la aplicación levanta servidores o usa una base de datos local, decidir cómo evitar choques de puertos o datos entre tareas.

## 7. Ajustar las herramientas al repositorio

- [ ] Comprobar que la búsqueda de VS Code, linters y tests no escanean `.worktrees/` (código duplicado). Si lo hacen, excluir la carpeta en su configuración.
- [ ] Comprobar que `claude --continue` dentro de un worktree retoma la conversación de esa tarea (`tarea abrir`).

## 8. Prueba piloto

- [ ] Elegir dos o tres tareas reales independientes (que no toquen los mismos archivos) y llevarlas en paralelo de principio a fin: `tarea nueva` → trabajo → `tarea push` → CI → revisión → merge → `tarea cerrar`.
- [ ] Probar `tarea sync` en una tarea que lleve días abierta para verificar el rebase.
- [ ] Anotar qué ha fallado o molestado y ajustar el script y el `README.md`.


## 9. Paridad Windows (`tareas.ps1`)

- [ ] Portar a `tareas.ps1` lo que solo tiene zsh: aviso de spec en `tarea cerrar`, `tarea delegar` y el soporte de GitHub en `tarea push` (`gh pr create --draft`, detectando la plataforma por la URL de `origin`).

## 10. Hallazgos del piloto F-2 (25 nov 2026, `agente-empleo-claude`)

- [x] Repos que exigen títulos de PR *conventional commits*: `tarea push` (GitHub) usa ahora el asunto del primer commit.
- [ ] Los worktrees viven dentro del repo (`.worktrees/`) y las herramientas del repo que recorren el disco los ven: en el piloto, `tools/security_guards.py` falló por el `.gitignore` del worktree (solo en local; el CI no lo ve). Valorar `TAREA_DIR` fuera del repo (p. ej. `../<repo>.worktrees/`) o documentarlo.
- [x] Criterio: `tarea` es para trabajo paralelo del usuario; cambios puntuales de Claude, con rama normal.
