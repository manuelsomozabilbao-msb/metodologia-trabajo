# delegar: una tarea que hace Claude solo y me deja una PR en draft

Cuarta pieza de la metodología. Una tarea **bien definida** (o una spec `S-n`) la lleva un agente
en segundo plano, en su propia rama: encargo → código → verificación → **juez** → PR en draft.
Yo solo intervengo dos veces: al aprobar el encargo y al aprobar la PR.

**Qué es y qué no (9 dic 2026).** Claude Code ya hace de *harness*: sesiones en paralelo con su
worktree, sesiones en la nube, seguimiento de la PR (Auto-fix, `/steward`), revisión de bugs
(`/code-review`), hooks y `/goal`. `delegar` no repite nada de eso: es **el contrato** del
encargo (qué es "hecho", cómo se demuestra, cuándo pararse y qué no se hace nunca) y el **juez**
que lo comprueba. Versión anterior (orquestación propia con `tarea delegar` y `claude --bg`):
tag `antes-de-retirar-tarea` del repo.

| Fichero | Qué es |
|---|---|
| `SKILL.md` | La skill `/delegar` (con el plugin, `/metodologia:delegar`): el ciclo, cuándo bloquearse y lo que nunca hace |
| `agents/juez.md` | Subagente de solo lectura y contexto limpio: ¿cumple los criterios, respeta el alcance y está demostrado? → `APROBADO` / `CAMBIOS` (máx. 3 rondas) |

## Principio: el cambio no toca sus propias comprobaciones

Tomado del equipo de Claude Code (tema 9 del learning path). Los criterios los fija **mi
sesión** y los apruebo **yo** antes de lanzar; el agente delegado los copia, no los escribe ni
los cambia. Si están mal, se bloquea. El juez lee la spec y `REVIEW.md` de la **rama base** y
rechaza una rama que los toque.

## ¿Delego o no?

```
¿Puedo escribir 3–7 criterios comprobables?
  ├─ no  → trabajo con persona en el bucle hasta que se concrete
  └─ sí  → ¿es una sola pieza?
             ├─ sí → delegar
             └─ no → spec-plan primero (P-n → S-n) y delegar cada S-n
```

## Cómo se usa

### Desde una sesión abierta (lo normal)

Digo **"delega esto"** (o "delega la S-3"). Mi sesión, que tiene el contexto:

1. Comprueba que salen 3–7 criterios comprobables **por el agente** (test, comando o salida de
   una ejecución). Si no, me lo dice y propone concretar o pasar por spec-plan.
2. Redacta el **encargo**: objetivo, ficheros relevantes, criterios, fuera de alcance, y cómo
   verificarlo si no es obvio. Lo que solo puedo comprobar yo (el móvil, producción) va en una
   lista aparte, **Verificación humana tras la PR**, que el juez no juzga. Propone el nombre de
   rama.
3. **Me lo enseña y espera mi OK.**
4. Lo lanza según el repo:

| Repo | Cómo se lanza | Seguimiento |
|---|---|---|
| GitHub, con el Mac encendido | Sesión nueva de la app, en su propio worktree, con el mensaje `/metodologia:delegar` + encargo | Fila de la sesión en la app; al terminar, aviso en la sesión que la lanzó |
| GitHub, con el portátil cerrado | Sesión en la nube (desde la app, claude.ai/code o el móvil) con `/metodologia:delegar` + encargo | La sesión en la nube y la PR |

### Revisión

- La PR llega en draft con criterios, **verificación** (tests · ejecución real · `/code-review`
  · juez) y riesgos.
- CI y comentarios de la PR: Auto-fix o `/steward` (GitHub). Aprobar y mergear es siempre mío.
- Bloqueada: las preguntas están al final de la sesión.

## Requisitos

- **Nube:** allí no existe `~/.claude`. Declarar el plugin en el `.claude/settings.json` del
  repo **no funciona**: la sesión lo ignora (probado el 9 dic, tema 10 A2). Hay que instalarlo
  en el **script de preparación de un entorno de la nube** sin secretos (por ejemplo,
  `delegar`), que corre antes de que empiece la sesión:

  ```bash
  claude plugin marketplace add manuelsomozabilbao-msb/metodologia-trabajo
  claude plugin install metodologia@metodologia-trabajo
  ```

  La app de Claude en GitHub necesita acceso también a `metodologia-trabajo` (comprobado: la
  sesión lo lee). *El script de preparación aún no está probado.* Si falla, la alternativa es
  copiar la skill y el juez dentro del repo (`.claude/skills/delegar/` y `.claude/agents/juez.md`).

- **Recomendado por repo** (tema 9): una skill `verify` en `.claude/skills/verify` que arranque
  y ejercite el cambio de verdad, y un `REVIEW.md` en la rama base con lo que el juez y
  `/code-review` deben mirar.

## Límites

- En local, la sesión necesita el ordenador encendido.
- Solo repos de GitHub (la metodología ya no cubre GitLab).
- El juez recibe los criterios del agente delegado. Lo que lo protege es que los copia
  literalmente y que yo veo en la PR los mismos criterios que aprobé; con spec, además, el juez
  los compara con la base.

## Por qué los criterios tienen que poder comprobarse sin mí

Probado el 9 dic 2026 (fase O2 del tema 2): el juez, sobre la PR de una spec real, dio
`CAMBIOS` en tres de cuatro criterios porque su comprobación decía "manual" (mirar el móvil,
ejecutar la rutina) y solo había tests sustitutos. Tenía razón, y un agente delegado nunca
habría podido cumplirlos. De ahí la lista aparte de verificación humana.

