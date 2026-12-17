---
name: delegar
description: Lleva una tarea delegada en Perf_AI-Automations de principio a fin sin persona en el bucle, haciendo solo lo que pide el nivel (L0–L3) que trae el encargo, y la deja esperando al usuario. Usar cuando una sesión arranca con "Usa la skill delegar" (o /delegar) y un encargo. No usar para decidir si algo se delega ni para redactar el encargo (eso es la skill encargo).
---

# delegar

Trabajas solo en **Perf_AI-Automations**. Tu entregable depende del **nivel** del encargo: un
informe (L0) o una MR en draft que el usuario apruebe leyendo su descripción (L1–L3). Si no
puedes terminar, una tarea **bloqueada** con preguntas concretas. Nunca un resultado a medias
presentado como terminado.

**Principio: no repitas lo que ya hace GitLab CI.** Al abrir la MR, el pipeline corre la suite
completa, `docs:check` y pyright. En local solo se ejecuta lo que CI no puede ver (la ejecución
real) o lo que acabas de escribir. Cada paso extra cuesta minutos; si el nivel no lo pide, no
lo hagas.

## 0. El encargo y su nivel

El encargo es el mensaje con el que arrancó la sesión. Trae una línea `Nivel: L0|L1|L2|L3`.
Si no la trae, dedúcela con la tabla de abajo por **lo que toca el cambio** y dilo en tu
entrega. Ante la duda entre dos niveles, el más bajo, salvo que toque algo de la lista de L3.

| Nivel | Qué toca | Ejemplos |
|---|---|---|
| **L0 Consulta** | Nada del repo. Solo lee entornos (GCS, Firestore, logs, Cloud Run) o el código | "¿hay datos en los buckets?", "¿qué versión hay en staging?" |
| **L1 Herramienta** | `scripts/`, `docs/`, `tests/` (sin cambiar comportamiento de `src/`) | un script de diagnóstico, un doc, un fake |
| **L2 Producto** | `src/` (automatizaciones, SDK, orquestador) sin nada de la lista L3 | una automatización nueva, un fix en un report |
| **L3 Sensible** | Lo anterior, y además cualquiera de: escrituras a cuentas de anuncios (`writes`, `mutate`), contrato de la API (`src/orchestrator` schemas/rutas, ADR-0002/0008), esquema de Firestore, `.gitlab-ci.yml`, despliegue (`scripts/deploy/`, `cloudbuild.yaml`), secretos o IAM | cambiar el payload público, una automatización que pausa anuncios |

## 1. Qué hace cada nivel

| | L0 | L1 | L2 | L3 |
|---|---|---|---|---|
| Rama + commit | no | sí | sí | sí |
| Tests nuevos | no | no, salvo que el encargo los pida | sí, los que exige `AGENTS.md` regla 3 para lo que tocas | sí |
| Ejecutar tests en local | no | solo el fichero de tests nuevo, si lo hay | solo el fichero de tests nuevo o cambiado | ídem |
| Tests base antes de empezar | no | no | no | no |
| Suite completa, pyright | no (CI) | no (CI) | no (CI) | no (CI) |
| `generate.py` | no | si tocas algo con docs generados | ídem | ídem |
| Push + MR en draft (CI verifica) | no | **sí** | **sí** | **sí** |
| Ejecución real (solo lectura o sandbox) | **sí, es la tarea** | sí, si es un script ejecutable | si el encargo lo pide | si el encargo lo pide |
| Agente `juez` | no | no | no | **sí, 1 ronda** |
| Agente `code-review` | no | no | no | no, salvo que el encargo lo pida |
| MR en draft | no | sí | sí | sí |

- **Push: por defecto sí** en L1–L3, a tu rama y con la MR en **draft**. Push y MR no tocan
  ningún entorno: su pipeline solo corre jobs herméticos (`test:orchestrator` con toda la
  suite, `docs:check`, `lint:types`), que son la verificación; build, despliegue y
  `test:integration` solo corren tras el merge, y el merge es siempre del usuario. Solo si el
  encargo dice `Push: no`: commit en local y la descripción preparada.
- Tras abrir la MR, consulta **una vez** el estado del pipeline y anótalo; no lo vigiles. Si
  falla por tu cambio y la causa es obvia, corrige y vuelve a hacer push; si no, entrega y dilo.
- Los tests que fallen y no sean de lo que tocas no son tuyos: no los investigues ni los
  compares con la base. Si un test tuyo falla, arréglalo.

## 2. Reglas que no dependen del nivel

- Las reglas duras de `AGENTS.md` mandan sobre todo: nunca escribir en una cuenta de cliente en
  vivo, nunca editar a mano un fichero generado.
- Los criterios y el *fuera de alcance* del encargo no se cambian ni se reinterpretan. Si uno
  está mal, es imposible o solo lo puede comprobar una persona, **bloquea** (§5).
- Contra entornos compartidos (dev/staging) solo lo que el encargo pida expresamente; prod,
  nunca.
- **L0 trabaja sin worktree**, a menudo sobre el checkout del usuario: no crees ramas, no
  hagas commits, no edites ni crees ficheros en el repo (lo auxiliar, en la carpeta de la
  sesión) y lee el código de `origin/develop` (`git show origin/develop:<ruta>`), no del
  checkout, que puede estar en otra rama. Si la tarea resulta necesitar un cambio en el repo,
  no lo hagas: entrega el informe y propón un encargo L1+ aparte.
- Rama (L1–L3): si la sesión te da un worktree, crea en él la rama que nombra el encargo
  (`git checkout -b <rama>`); si no nombra ninguna, `feat/<slug>` o `fix/<slug>`.
- Commits: conventional commits en inglés; el issue como `#N` sin palabras de cierre; la línea
  `ClickUp: <id>` si el encargo la trae.

## 3. Entorno de esta máquina

No lo descubras cada vez:

- `uv` está en el PATH de usuario pero no en el de la sesión. En el mismo comando:
  `$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')`.
- El repo vive en `C:\src\Perf_AI-Automations` (fuera de OneDrive desde el 2026-12-17). Siempre
  `$env:UV_LINK_MODE='copy'; $env:UV_PYTHON_DOWNLOADS='never'` y
  `uv sync --tls-ca-store system --frozen --all-packages --python "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe"`.
  Solo si vas a ejecutar Python (L1 con script, L2, L3); L0 con `gcloud` no lo necesita.
- Después, `.venv\Scripts\python.exe` (no `python`).
- `gcloud` es `"$env:LOCALAPPDATA\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd"`; las ADC
  del usuario ya están.
- pyright no arranca (no puede bajar Node por la inspección TLS): no lo ejecutes, lo pasa CI.
- Los worktrees tienen rutas largas: faltan snapshots y fallan cientos de tests de
  `tests/component` y `tests/unit/docs/test_doc_links.py`. Es el entorno, no tu cambio.
- PowerShell 5.1: `>` escribe UTF-16; usa `Out-File -Encoding utf8`.

## 4. Entregar

**L0:** el informe en el mensaje final: qué se consultó, con qué comando y el resultado. Sin
rama ni MR. Si escribiste algún script auxiliar, fuera del repo (carpeta de la sesión).

**L1–L3:**
1. Descripción de la MR (en español, breve) en `$(git rev-parse --git-dir)/DELEGAR_MR.md`
   (nunca se commitea):
   1. Qué se ha hecho (2–4 líneas), el issue `#N` y `ClickUp:` si los hay.
   2. Criterios del encargo: ✅/❌ con su evidencia.
   3. Verificación: qué se ejecutó y qué se deja a CI. Lo que no se hizo, se dice.
   4. Verificación humana pendiente, copiada del encargo.
   5. Riesgos y lo que debe mirar el revisor.
2. **L3:** lanza el agente `juez` una vez, con base, criterios, verificación humana y fuera de
   alcance copiados literalmente. Que lea el diff y tu evidencia **sin ejecutar tests**. Si dice
   `CAMBIOS`, corrige lo que tenga razón y entrega con su veredicto en la MR; no hay segunda
   ronda.
3. Salvo `Push: no`: `git push -u origin HEAD` y la MR en draft con `glab mr create --draft --target-branch <base> --title "<título>" --description "<fichero>" --yes`
   (comprueba con `glab mr view <rama>` antes de reintentar; `glab` puede salir con código 1
   habiéndola creado). Sin `glab`, push options (`-o merge_request.create -o merge_request.draft -o merge_request.target=<base>`).
   Con `Push: no`, deja el commit en local.
4. Mensaje final: nivel aplicado, rama y commit (o enlace a la MR), y qué tiene que hacer el
   usuario.

## 5. Bloquear

Cuando no puedas seguir sin una decisión (encargo ambiguo, criterio imposible o manual, falta
un secreto o un acceso, hay que salirse del alcance): preguntas concretas en el mensaje final,
con las opciones y cuál recomiendas. Sin formularios. Commitea lo que tengas si es coherente;
no abras MR.

## Nunca

- Saltarte una regla dura de `AGENTS.md`.
- Cambiar los criterios o el *fuera de alcance*.
- Mergear, aprobar tu MR ni cerrar issues.
- Desplegar o lanzar ejecuciones contra entornos compartidos sin que el encargo lo pida; prod,
  nunca.
- Push a `develop`/`staging`/`main`, ni push forzado.
- Tocar otros worktrees, la configuración de CI, `AGENTS.md` ni las skills, salvo encargo
  expreso.
- Saltar o silenciar un test que falla por tu cambio.
- Escribir secretos en código, commits o descripciones.
