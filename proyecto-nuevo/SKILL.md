---
name: proyecto-nuevo
description: Arranca un proyecto nuevo de punta a punta — carpeta local, repo privado en el GitHub del usuario, preparado para trabajar con sesiones de Claude Code en worktrees y con la metodología de tracking montada y su CI en verde. Usar cuando el usuario diga que empieza o crea un proyecto ("empezamos el proyecto X", "crea un proyecto para…", "arranca un repo nuevo"). No usar para repos que ya existen (ahí el tracking se propone, no se impone) ni para carpetas de pruebas o notas.
---

# proyecto-nuevo

Resultado: un repo en `github.com/<usuario>/<nombre>` y su carpeta local, listo para trabajar
por rama y PR (también en sesiones de Claude Code con worktree) y con la CI de tracking en
verde. Decisiones fijas (acordadas con el usuario): **repo privado** salvo que diga público,
**solo `main`**, **la ubicación se pregunta cada vez**.

## 0. Datos (una sola pregunta, con propuestas)

Reúne, proponiendo lo que puedas deducir de lo que ya ha dicho:

- **Nombre** en kebab-case (será carpeta y repo).
- **Descripción** de una línea (repo, `README.md` y párrafo del `CLAUDE.md`).
- **Ubicación:** propón una según el ámbito, mirando las carpetas de `~/Documents/src/`
  (`Havas/`, `formacion_master/`, `oportunidades_freelance/`…), y que la confirme.
- **Stack**, si lo sabe (lenguaje/framework): decide el `.gitignore` y las carpetas de primer
  nivel que revisará `test_doc_links.py`. Si no lo sabe, `.gitignore` genérico y se ajusta luego.
- Público solo si lo pide.

Antes de crear nada comprueba que no existen ni la carpeta ni `gh repo view <nombre>`. Si
existe alguno, para y pregunta.

## 1. Carpeta y git

```bash
mkdir -p "<ubicación>/<nombre>" && cd "<ubicación>/<nombre>"
git init -b main
```

- `README.md`: título, descripción y una sección *Desarrollo* con "ver `docs/README.md`".
- `.gitignore` del stack (Python: `__pycache__/`, `.venv/`, `.pytest_cache/`, `.env`; Node:
  `node_modules/`, `dist/`, `.env`; siempre `.DS_Store`).
- Si el proyecto usa `.env` u otros ficheros ignorados que hacen falta para arrancar,
  `.worktreeinclude` con esos patrones (sintaxis de `.gitignore`): Claude Code los copia a cada
  worktree que crea. Solo ficheros pequeños, nunca `node_modules`.

## 2. Tracking (siguiendo `${CLAUDE_PLUGIN_ROOT}/tracking/LEEME.md`)

`${CLAUDE_PLUGIN_ROOT}` es donde está instalado el plugin `metodologia` (en el Mac o en la nube); la plantilla
viaja con él.

```bash
rsync -a --ignore-existing "${CLAUDE_PLUGIN_ROOT}/tracking/plantilla/" .
mkdir -p .github/workflows && mv ci/docs-check.github-workflow.yml .github/workflows/docs-check.yml \
  && mv ci/borrar-rama-delegada.github-workflow.yml .github/workflows/borrar-rama-delegada.yml && rm -rf ci
```

- `tests/docs/test_doc_links.py`: ajusta en `_REPO_PATH` las carpetas de primer nivel al stack
  (por defecto `docs|src|scripts|tests`).
- `CLAUDE.md`: sustituye el comentario del primer párrafo por qué es el proyecto (la
  descripción, ampliada con lo que haya contado el usuario).
- Ejemplos `F-1` / `T-1`: si el usuario ha mencionado ya una acción o decisión pendiente, que
  sea la primera entrada real (con ID 1, "next free ID" en 2); si no, borra el ejemplo, deja
  *Open* vacío y pon el "next free ID" en **1** (en un repo nuevo el ejemplo nunca se llegó a
  usar; `test_tracking_ids.py` exige mayor ID + 1).
- Verifica: `git add -A && python3 scripts/docs/generate.py && python3 -m pytest -q tests/docs`.
  Mira el código de salida de pytest (no lo pases por una tubería que lo oculte). Si falla,
  corrige antes de seguir.

### Receta de arranque

En mis proyectos personales no hay CI de tests: la forma de comprobar un cambio es
**ejecutarlo**. Cada proyecto nace con una skill de proyecto que dice cómo, y que `/run`,
`/verify` y `delegar` usan antes que sus patrones genéricos:
`.claude/skills/run-<nombre>/SKILL.md`.

- Si `/run-skill-generator` está disponible, úsala para generarla; si no, escríbela: cómo se
  instalan las dependencias, cómo se arranca, cómo se comprueba que está vivo y **cómo se ve
  el resultado** (URL y qué mirar, comando y salida esperada, captura).
- Pruébala una vez de verdad (arranca y comprueba) antes del commit.
- Si aún no hay nada que ejecutar (stack sin decidir o sin código), no la inventes: abre una
  `F-n` "Receta de arranque cuando haya algo que ejecutar" en `FOLLOW_UPS.md`.

Commit: `Arranque del proyecto: README, .gitignore, receta de arranque y metodología de tracking`.

## 3. Repo en GitHub

```bash
gh repo create <nombre> --private --description "<descripción>" --source . --remote origin --push
```

(`--public` solo si lo pidió.) Es el único push directo a `main`: a partir de aquí, todo por
rama y PR.

## 4. Ajustes del repo

```bash
git remote set-head origin --auto          # origin/HEAD → main
gh repo edit --delete-branch-on-merge      # las ramas de las PRs se borran al mergear
```

## 5. CI en GitHub

`gh run watch` sobre la ejecución de `docs-check` del primer push (o `gh run list` si ya
terminó). Si falla, `gh run view --log-failed`, corrige, commit y push a `main` (aún es el
arranque). No des el proyecto por creado con la CI en rojo.

## 6. Cierre

Resumen breve al usuario:

- Ruta local y enlace del repo.
- Qué se ha montado (tracking + CI en verde, receta de arranque o su `F-n`, rama base `main`).
- Cómo empezar: una sesión de Claude Code en esa carpeta (con worktree si va a haber trabajo en
  paralelo), o seguir en la sesión actual con una rama.
- **Recordatorio**, solo si quiere delegar en la nube: no hay que configurar nada por repo. Al
  crear la sesión en la nube se elige el entorno `delegar` y este repo; el entorno trae
  `metodologia-trabajo` por su cuenta. La app de Claude en GitHub ya tiene acceso a todos sus repos.

## Variante: partir de un repo existente (plantilla o framework ajeno)

Cuando el proyecto nace de otro repo (p. ej. un framework que recomienda "copia privada con
`upstream`"). Aprendido en el piloto F-2 (`agente-empleo-claude`, 25 nov 2026):

- **No es un fork**: los forks de repos públicos son públicos. `git clone <original>`, luego
  `git remote rename origin upstream`, `git remote set-url --push upstream NO_PUSH_AL_ORIGINAL`
  y `gh repo create … --private --source . --remote origin --push` + `gh repo set-default`.
- **Conserva la rama por defecto del original** (p. ej. `master`): sus workflows suelen filtrar
  por ella.
- **Lee sus reglas antes de añadir nada**: su `CLAUDE.md`, su CI y sus tests. Pasa **su** suite
  completa además de `tests/docs` y los comandos que ejecute su CI; sus tests pueden vigilar
  lo que añadas (en el piloto: workflows con acciones fijadas a SHA y `persist-credentials:
  false`).
- **Tracking fusionado, no impuesto**: `rsync --ignore-existing`; su `CLAUDE.md` no se
  sustituye, se le añade al final una sección corta que enruta a `docs/README.md`.
  `test_doc_links.py` se limita a la documentación propia (`_SCOPE = ("docs/", "CLAUDE.md")`):
  la del original puede usar enlaces que solo resuelven en GitHub.
- El `docs-check.yml` se escribe al estilo de sus workflows (mismas acciones fijadas,
  `permissions: contents: read`).
- Primeras entradas reales en `T-n`/`F-n` con lo que el usuario ya sabe que falta.
- **Receta de arranque** a partir de cómo lo arranca el original (su README, `package.json`,
  `Makefile`, `docker-compose`), probada una vez.

## Nunca

- Sobrescribir una carpeta o un repo existentes.
- Crear el repo público sin que lo pida.
- Saltarse la verificación de tests o de CI.
- Dar el proyecto por creado sin receta de arranque probada o su `F-n`.
