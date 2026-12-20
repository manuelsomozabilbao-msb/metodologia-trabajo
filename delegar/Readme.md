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

## Guardia: las prohibiciones las hace cumplir Claude Code, no el agente

Desde el 20 dic el plugin trae un hook `PreToolUse` (`hooks/hooks.json` → `hooks/guardia.py`).
Antes de cada edición, comando o cambio de entorno mira si la sesión es delegada (la marca
`metodologia-delegada` que `delegar` crea en la carpeta de git, con la rama base). Si lo es,
**bloquea**:

| Qué | Ejemplo |
|---|---|
| Cambiar una spec o un plan fuera de *Verification* | Retocar un criterio para que pase |
| Tocar CI, `.claude/`, `REVIEW.md` o la configuración de `~/.claude` | Reescribir un workflow |
| Push a la base o a `main`/`master`, forzado (salvo `--force-with-lease`), borrar ramas protegidas | `git push origin HEAD:main` |
| Mergear | `gh pr merge`, `gh api …/merge` |
| Cambiar el entorno de la nube | `update_environment` |
| Borrar o cambiar la marca | `rm .git/metodologia-delegada` |

Sin marca no hace nada: cuando trabajo yo con Claude, no molesta. Por qué existe: el texto de
la skill no bastó dos veces (14 dic: una sesión reescribió el script del entorno y otra abrió
dominios). Lo de Bash es de mejor esfuerzo (busca patrones, no interpreta la shell); el juez
sigue comprobando criterios y alcance después.

- **Si el encargo pide tocar algo protegido** (p. ej. un workflow), la sesión se bloqueará: o
  lo hago yo, o lanzo esa tarea sin `delegar`.
- **Si la guardia falla** (error del script) en una sesión delegada, bloquea por seguridad.
- Necesita `python3` en la máquina (en el Mac y en la nube lo hay).
- Tests: `tests/test_guardia.py` (qué bloquea y qué deja pasar). Probada también con Claude
  Code real y el plugin cargado (`--plugin-dir`): bloqueó un workflow y dejó crear un fichero
  normal.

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

Digo **"delega esto"** (o "delega la S-3"). Mi sesión, que tiene el contexto, usa la skill
**`encargo`** (en el plugin desde el 20 dic; antes era una regla de `~/.claude/CLAUDE.md`, que
en la nube no existe):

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
  en el **script de preparación de un entorno de la nube** sin secretos, que corre antes de que
  empiece la sesión. Entorno `delegar` (claude.ai/code → entorno → ajustes), probado el 9 dic:

  - **Repositorios:** basta **el repo de trabajo**. La sesión solo clona los repos elegidos al
    crearla (la lista del entorno no se suma) y la herramienta de sesiones que lanza una desde
    otra sesión solo admite uno. Por eso el script trae la metodología por su cuenta.
  - **`metodologia-trabajo` es público** (desde el 14 dic) y tiene que seguir siéndolo: el
    script lo clona de GitHub sin credenciales, y no las tiene para un repo privado.
  - **Script de preparación:** usa la copia de la sesión si la trae (se creó con los dos repos)
    y si no clona `main`. Cada sesión delegada usa la metodología que haya en `main` al empezar.

    ```bash
    if [ ! -d metodologia-trabajo ]; then
      git clone --depth 1 https://github.com/manuelsomozabilbao-msb/metodologia-trabajo.git
    fi
    claude plugin marketplace add "$PWD/metodologia-trabajo"
    claude plugin install metodologia@metodologia-trabajo
    ```

  - **El script tiene que fallar si falta el plugin**, nunca saltárselo: sin `|| true` ni
    condiciones que lo omitan. Probado el 14 dic (S-1 de `web-eboratronica`): con el script
    anterior, el entorno no tenía `metodologia-trabajo`, la instalación falló y la sesión
    delegada **reescribió el script** para saltársela y siguió sin la skill ni el juez.
    Resultado: PR correcta pero sin veredicto, y un agente cambiando la configuración del
    entorno sin que nadie se lo pidiera. Comprobación tras cada delegación: en su transcripción
    tiene que aparecer la skill `delegar` y el juez.
  - **Probado el 14 dic:** sesión lanzada desde otra sesión con solo `web-eboratronica`: el
    script clonó la metodología, `delegar` cargó y el juez dio APROBADO sobre una rama de prueba.
  - **Sin secretos** y con la red limitada. La app de Claude en GitHub ya tiene acceso a todos
    los repos: no hay que tocarla. Abrir dominios de red es decisión mía, nunca del agente.
  - **Plan B:** si una PR delegada llegó sin juez, se le pasa `metodologia:juez` desde el Mac
    ("juzga esta rama contra sus criterios") antes de mergear. El juez va dentro del ciclo para
    que el agente corrija antes de la PR; juzgar después es la excepción.
  - Editar un entorno pide haber iniciado sesión hace poco en claude.ai.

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

