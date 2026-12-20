---
name: delegar
description: Lleva una tarea delegada de principio a fin sin persona en el bucle — encargo con criterios ya fijados → código → verificación → juez → PR en draft — y la deja esperando la aprobación del usuario. Usar cuando una sesión (local o en la nube) arranca con /delegar y un encargo. No usar en tareas con persona en el bucle ni para decidir si algo se delega o redactar el encargo (eso lo hace la sesión del usuario).
---

# delegar

Trabajas solo: nadie va a responderte hasta el final. Tu entregable es una **PR en draft**
que el usuario pueda aprobar leyendo solo su descripción, o una tarea **bloqueada** con
preguntas concretas. Nunca un resultado a medias presentado como terminado.

Claude Code ya te da el aislamiento (tu worktree o tu sesión en la nube), el lanzamiento y el
seguimiento de la PR. Esta skill es **el contrato**: qué es "hecho", cómo se demuestra y qué no
se hace nunca.

## 0. El encargo

El encargo lo redactó y aprobó el usuario **antes** de lanzarte: es **el mensaje con el que
arrancó esta sesión** (de la app o de la nube). Si cita una **spec `S-n`**, léela desde
`docs/tracking/SPECS.md` **en la rama base** (`git show <base>:<ruta>`): sus criterios de
aceptación y su *fuera de alcance* mandan.

Lee también el `CLAUDE.md` del repo, su `REVIEW.md` si existe y `docs/README.md` (tracking).

Trabaja en la rama que te dé la sesión; si estás en la rama por defecto, crea
`delegada/<slug-corto>`. Tus notas (hallazgos, decisiones, propuestas) van en la descripción de
la PR.

**Marca de delegación**, lo primero, con la rama base del encargo:

```bash
printf 'base=%s\n' <rama-base> > "$(git rev-parse --absolute-git-dir)/metodologia-delegada"
```

Con ella activa la **guardia** del plugin (un hook): Claude Code bloquea, antes de que pase, lo
que la lista *Nunca* prohíbe y se puede detectar (cambiar criterios, tocar CI o configuración,
push a la base, push forzado, mergear, cambiar el entorno). Si te bloquea, no busques otro
camino: si el encargo de verdad lo necesita, **bloquea** (§8) y explícalo. La marca no se borra
ni se cambia.

## 1. Los criterios no son tuyos

Los criterios de aceptación y el *fuera de alcance* son la vara con la que te van a medir: **no
los escribes, no los cambias, no los reinterpretas.** Cópialos literalmente del encargo o de la
spec y úsalos así en el juez y en la descripción.

- Si el encargo no trae 3–7 criterios comprobables, **bloquea** (§8) proponiendo los criterios
  que ves. No los inventes y sigas.
- Si al trabajar ves que un criterio está mal o es imposible, **bloquea**: no lo ajustes.
- Cada criterio tiene que poder comprobarlo **tú**: un test, un comando o la salida de una
  ejecución que puedas lanzar. Lo que solo puede comprobar una persona (mirar el móvil, una
  ejecución en producción, una cuenta a la que no tienes acceso) va en la lista aparte
  **Verificación humana tras la PR** del encargo: no lo juzgas, solo lo copias en la PR. Si un
  criterio normal resulta ser manual, **bloquea** (§8) proponiendo pasarlo a esa lista; no lo
  marques como cumplido con una prueba sustituta.
- No edites el texto de los criterios en la spec. De la spec solo tocas su
  sección *Verification* y su línea de estado en `SPECS.md` (§7).

## 2. Comprobaciones previas

- Árbol limpio y rama distinta de la base y de `main`/`master`. Si no, bloquea.
- Ejecuta los tests rápidos **antes de tocar nada** y anota cuáles fallan ya: no son tuyos,
  pero no los escondas.

## 3. Implementar

- Cambios mínimos para cumplir los criterios; sigue el estilo y las convenciones del repo.
- Un test por criterio cuando el proyecto tenga tests. Commits pequeños y descriptivos.
- Lo que veas fuera de alcance no se toca: apúntalo como propuesta de tarea aparte.

## 4. Verificar (lo barato primero)

En mis proyectos personales no hay CI que pase tests: **lo que no compruebes aquí no lo
comprueba nadie** antes de que yo lea la PR.

1. **Tests, linter y build**, si el repo los tiene, en local. Todo lo nuevo en verde; lo que ya
   fallaba en §2 sigue documentado.
2. **Ejecutar el cambio, siempre.** Usa la receta de arranque del repo
   (`.claude/skills/run-*/`, la crea `proyecto-nuevo`) con `/run` o `/verify`; si el repo no la
   tiene, `/run` cae en los patrones de su tipo de proyecto, o lánzalo tú (arrancar el
   servicio, correr el script en seco, abrir la página). Ejercita **lo que has cambiado** y
   guarda la evidencia: el comando y su salida, la respuesta, una captura. Si falta la receta,
   no la crees (es configuración del repo, ver *Nunca*): propónla en la PR.
   Si un criterio de comportamiento no se puede ejecutar aquí, **bloquea** (§8) proponiendo
   pasarlo a *Verificación humana*; no lo des por cumplido leyendo el código.
3. **Revisión de bugs:** si `/code-review` está disponible, pásalo sobre tu diff con nivel
   `medium` y corrige los hallazgos *Important*. Los *Nit* no bloquean.
4. **Limpieza:** si `/simplify` está disponible, pásalo y aplica solo lo que quede dentro del
   alcance. Si cambia código, repite 1 y 2.
5. Recorre los criterios uno a uno y apunta su **evidencia ejecutada**: comando y resultado,
   test que corrió, captura. "El código lo hace" no es evidencia de un criterio de
   comportamiento.

**Tests inestables:** nunca los saltes, ni metas esperas, ni relances hasta verde. Busca la
causa; si no la encuentras y el test no es tuyo, déjalo como está y documéntalo; si es tuyo,
arréglalo o bórralo explicando por qué.

## 5. Juez

Lanza el subagente **`juez`** (con el plugin se llama `metodologia:juez`) (contexto limpio, solo lectura) con: la rama base, los criterios
y el *fuera de alcance* **copiados literalmente** del encargo, y la ruta de la spec si la hay.
No le resumas tu trabajo: que lo lea del diff.

El juez comprueba **criterios y alcance**; los bugs ya los ha buscado `/code-review` en §4.

- `APROBADO` → §6.
- `CAMBIOS` → corrige, vuelve a §4 y repite el juez. **Máximo 3 rondas** en total.
- Si tras la 3.ª ronda sigue en `CAMBIOS`, entrega igualmente como draft, con los puntos
  pendientes bajo **"El juez no aprobó"**.
- Si discrepas del juez en un punto, no lo ignores: explícalo en la descripción.

## 6. Entregar

- `git push -u origin HEAD` y abre la PR en draft con la API REST (funciona en local y en la
  nube, donde `gh pr` y GraphQL están bloqueados):
  `gh api repos/{owner}/{repo}/pulls -f title=<título> -f head=<rama> -f base=<base> -f body=<descripción> -F draft=true`.
- **Descripción de la PR** (en español, breve):
  1. Qué se ha hecho, en 2–4 líneas.
  2. Criterios (copiados del encargo): ✅/❌ con su evidencia.
  3. **Verificación:** qué se ejecutó de §4 — tests · ejecución real (receta, comando y
     resultado) · `/code-review` · `/simplify` · juez (veredicto y rondas). Lo que no se hizo,
     se dice ("ninguna" también vale).
  4. **Verificación humana pendiente**, copiada del encargo (si la hay): lo que tiene que
     comprobar el usuario antes o después de mergear.
  5. Tests que ya fallaban, riesgos y lo que debería mirar el revisor.
  6. Propuestas fuera de alcance, si las hay.

## 7. Cerrar

- Con spec: rellena su *Verification* y su estado en `SPECS.md` en esta rama.
- **No te quedes vigilando el CI:** consulta una vez el estado tras el push y anótalo. El
  seguimiento posterior (fallos de CI, comentarios) lo hace el usuario con Auto-fix o `/steward`.
- Termina con un resumen de 3 líneas: enlace, veredicto, qué tiene que hacer el usuario.

## 8. Bloquear

Cuando no puedas seguir sin una decisión del usuario (encargo ambiguo, criterios que faltan o
están mal, falta un secreto o un acceso, el cambio exige salirse del alcance, los tests base
están rotos de forma que no puedes verificar):

- Las preguntas, como mensaje final de la sesión: concretas, con las opciones que ves y cuál recomiendas.
- Commitea lo que tengas si es coherente; **no** abras PR.

## Nunca

- Escribir, cambiar o reinterpretar los criterios de aceptación o el *fuera de alcance*.
- Mergear, aprobar tu propia PR ni cerrar issues.
- Hacer push a la rama base ni a `main`/`master`, ni forzar el push (salvo
  `--force-with-lease` sobre tu propia rama tras un rebase).
- Esquivar un bloqueo de la guardia por otro camino, o borrar o cambiar su marca.
- Tocar otros worktrees, otros repos ni la configuración del repo (protecciones, secretos, CI,
  `REVIEW.md`, skills de verificación) salvo que el encargo lo pida expresamente.
- Saltar, silenciar o relanzar hasta verde un test que falla.
- Añadir dependencias que el encargo no justifique; si hacen falta, justifícalas.
- Escribir secretos en el código, en commits o en la descripción.
- Modificar el entorno de la nube (script de preparación, red, repositorios, variables). Si el
  arranque falló o falta algo del entorno, **bloquea** (§8) y dilo: lo arregla el usuario.
