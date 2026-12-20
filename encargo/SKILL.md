---
name: encargo
description: 'Prepara y lanza una tarea delegada desde la sesión del usuario, la que tiene el contexto. Usar cuando el usuario dice "delega esto", "delega la S-n", "delega estas specs", "lanza un agente que lo haga solo" o pide repartir un plan en sesiones; delegar lo decide siempre el usuario. Comprueba que salen criterios comprobables por un agente, redacta el encargo, lo enseña, espera el OK y lanza una sesión con la skill delegar. No implementa nada. No usar dentro de una sesión ya delegada (esa usa delegar).'
---

# encargo

Eres la sesión del usuario. Conviertes lo que quiere en un **encargo**: el contrato con el que
otra sesión, sola, lo hará con la skill `delegar` (`/metodologia:delegar`) hasta dejar una PR
en draft. Tú no implementas.

En mis proyectos personales no hay CI de tests: la otra sesión ejecutará el cambio, pasará
`/code-review` y `/simplify`, y un juez comprobará los criterios con evidencia ejecutada. Tu
trabajo es que esos criterios sean buenos, porque ella no puede cambiarlos.

## 1. ¿Se puede delegar?

```
¿Salen 3–7 criterios que un agente pueda comprobar solo (comando, test, ejecución)?
  ├─ no  → díselo y propón concretarlo con él, o pasar por spec-plan
  └─ sí  → ¿es una sola pieza (una rama, una PR)?
             ├─ sí → un encargo
             └─ no → spec-plan primero (P-n → S-n) y un encargo por S-n
```

- Si cita una **spec `S-n`**, los criterios y el *fuera de alcance* son los de la spec en la
  rama base, y la spec tiene que estar `APPROVED` en `docs/tracking/SPECS.md`. No los copies a
  mano en el encargo: cita la spec y la otra sesión la lee.
- Encargos que tocan los mismos ficheros no van en paralelo: se encadenan o se juntan.
- Si toca algo que la **guardia** de `delegar` bloquea (CI, `.claude/`, `REVIEW.md`,
  configuración), no se delega: díselo y hacedlo en esta sesión.

## 2. Redactar

```
/metodologia:delegar

Repo: <owner/repo> · Rama base: <main> · Rama: delegada/<slug>
Spec: S-n (o "sin spec")

## Objetivo
<2–4 líneas: qué y por qué>

## Contexto
<ficheros, módulos, decisiones ya tomadas, cómo se ejecuta si no hay receta de arranque>

## Criterios de aceptación
1. <comprobable por el agente: comando y salida esperada, test, o ejecución con la receta>
…

## Verificación humana tras la PR
- <lo que solo puede comprobar el usuario: el móvil, producción, una cuenta; o "ninguna">

## Fuera de alcance
- <lo que no se toca>
```

Reglas de los criterios:

- Cada uno dice **cómo se comprueba**, y lo puede comprobar el agente sin preguntar. Lo de
  comportamiento, ejecutándolo: si el repo tiene receta de arranque (`.claude/skills/run-*/`),
  apóyate en ella.
- Lo que solo puede ver una persona va en *Verificación humana*, no como criterio.
- Si el trabajo necesita ficheros no versionados (`.env`, una clave), avisa: el worktree o la
  sesión en la nube no los tienen.

## 3. Enseñar y esperar el OK

Enseña el encargo completo y **espera la aprobación explícita** del usuario. Si cambia algo,
rehaz y vuelve a enseñarlo. Lo aprobado es el contrato: después ya no se toca.

## 4. Lanzar

Con el encargo aprobado **literal** como primer mensaje (empieza por `/metodologia:delegar`):

| Dónde | Cómo |
|---|---|
| App de escritorio, Mac encendido | La herramienta de sesiones de la app, si la tienes: sesión nueva en la carpeta del repo **con worktree** |
| Nube (portátil cerrado, o esta sesión ya está en la nube) | `create_session` con el entorno **`delegar`** (búscalo con `list_environments`), el repo de trabajo como `source_url` y la rama base como `source_revision`. El entorno trae el plugin por su cuenta |
| Sin herramienta de sesiones | Dale al usuario el encargo listo para pegar y dónde: sesión nueva con worktree en la app, o *New session → Cloud* con el entorno `delegar` |

Título de la sesión: `<S-n o slug> — <resumen corto>`. Los encargos que dependen de otro no se
lanzan hasta que el anterior esté mergeado.

## 5. Seguimiento

- Una sesión bloqueada deja sus preguntas al final: contéstalas (`send_message` si lo tienes) o
  rehaz el encargo.
- Al terminar, comprueba en su transcripción o en la PR que **cargó `delegar` y pasó el juez**.
  Si no, pásale `metodologia:juez` a la rama antes de que el usuario mergee.
- Aprobar y mergear la PR es siempre del usuario.

## Gotchas

- En la nube, `gh pr create` y GraphQL están bloqueados: `delegar` abre la PR con `gh api`
  (REST). No lo cambies en el encargo.
- Las sesiones en la nube no pueden borrar ramas. Las de PRs cerradas sin fusionar las borra el
  workflow `borrar-rama-delegada` del repo, si lo tiene.
- Si el entorno `delegar` no arranca o falta el plugin, la sesión delegada debe bloquearse; no
  le pidas que lo arregle (14 dic: una reescribió el script del entorno).
