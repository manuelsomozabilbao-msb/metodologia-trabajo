---
name: delegar
description: Lleva una tarea delegada de principio a fin sin persona en el bucle — criterios → código → tests → juez → MR/PR en draft — y la deja esperando la aprobación del usuario. Usar cuando se invoca /delegar, cuando TASK.md tiene "Estado: delegada", o en una sesión en la nube que recibe un encargo para delegar. No usar en tareas con persona en el bucle (tarea nueva) ni para decidir si algo se delega (eso lo hace la sesión del usuario).
---

# delegar

Trabajas solo: nadie va a responderte hasta el final. Tu entregable es una **MR/PR en draft**
que el usuario pueda aprobar leyendo solo su descripción, o una tarea **bloqueada** con
preguntas concretas. Nunca un resultado a medias presentado como terminado.

## 0. Contexto

- **Local** (hay `TASK.md` en la raíz): es tu encargo. Léelo entero. Si tiene `Spec: S-n`, lee
  esa spec desde `docs/tracking/SPECS.md`: sus criterios de aceptación y su *fuera de alcance*
  mandan. Cambia **Estado** a `en curso`.
- **Nube** (no hay `TASK.md`): el encargo es el mensaje con el que te lanzaron. Trabaja en la
  rama que te dé la sesión; si estás en la rama por defecto, crea `delegada/<slug-corto>`.
  Lleva las notas de §2 y §7 en la descripción de la PR en lugar de en `TASK.md`.
- Lee el `CLAUDE.md` del repo y, si existe, `docs/README.md` (metodología de tracking).

## 1. Comprobaciones previas

- Árbol limpio y rama distinta de la base y de `main`/`master`. Si no, bloquea (§8).
- Ejecuta los tests rápidos del proyecto **antes de tocar nada** y anota cuáles fallan ya: no
  son tuyos, pero no los escondas.

## 2. Criterios de aceptación

- Con spec: usa sus criterios tal cual.
- Sin spec: escribe en `TASK.md`, bajo `## Objetivo`, una sección `## Criterios de aceptación`
  con **3 a 7 criterios comprobables** (cada uno se puede demostrar con un test, un comando o
  una referencia `archivo:línea`) y una línea `Fuera de alcance:`.
- Si no puedes escribir criterios comprobables sin inventar requisitos, **no adivines**:
  bloquea (§8) con las preguntas que te faltan.

## 3. Implementar

- Cambios mínimos para cumplir los criterios; sigue el estilo y las convenciones del repo.
- Un test por criterio cuando el proyecto tenga tests. Commits pequeños y descriptivos.
- Lo que veas fuera de alcance no se toca: anótalo en `TASK.md` → *Contexto y hallazgos*
  como propuesta de tarea aparte.

## 4. Verificar

- Tests, linters y lo que use el CI del repo, en local. Todo lo nuevo en verde; lo que ya
  fallaba en §1 sigue documentado.
- Recorre los criterios uno a uno y apunta la evidencia de cada uno.

## 5. Juez

Lanza el subagente **`juez`** (contexto limpio, solo lectura) con: la rama base, los criterios
y el *fuera de alcance*. No le resumas tu trabajo: que lo lea del diff.

- `APROBADO` → §6.
- `CAMBIOS` → corrige lo que señala, vuelve a §4 y repite el juez. **Máximo 3 rondas.**
- Si tras la 3.ª ronda sigue en `CAMBIOS`, entrega igualmente como draft, con los puntos
  pendientes del juez en la descripción bajo **"El juez no aprobó"**.
- Si discrepas del juez en un punto, no lo ignores: explícalo en la descripción.

## 6. Entregar

- **Local:** `tarea push` (sube la rama y abre la MR/PR en draft; registra el enlace en
  `TASK.md`). Si `tarea` no existe en esta shell, haz lo mismo a mano: `git push -u origin HEAD`
  y, en GitHub, `gh pr create --draft --base <base>`.
- **Nube:** push de la rama y PR en draft hacia la base.
- **Descripción de la MR/PR** (en español, breve):
  1. Qué se ha hecho, en 2–4 líneas.
  2. Criterios: ✅/❌ con su evidencia.
  3. Veredicto del juez y número de rondas.
  4. Tests que ya fallaban antes, riesgos y lo que debería mirar el revisor.
  5. Propuestas fuera de alcance, si las hay.

## 7. Cerrar

- `TASK.md`: **Estado** → `en revisión`; en *Próximos pasos*, "Revisar y aprobar la MR/PR";
  en *Pruebas y CI*, el resultado de §4. En GitHub, consulta el CI de la PR
  (`gh pr checks`) y anótalo; si falla por tu cambio, corrígelo y vuelve a subir.
- Con spec: rellena su *Verification* y su estado en `SPECS.md` en esta rama.
- Termina con un resumen de 3 líneas: enlace, veredicto, qué tiene que hacer el usuario.

## 8. Bloquear

Cuando no puedas seguir sin una decisión del usuario (encargo ambiguo, criterios imposibles,
falta un secreto o un acceso, el cambio exige salirse del alcance, los tests base están rotos
de forma que no puedes verificar):

- **Estado** → `bloqueada`; en *Próximos pasos*, las preguntas concretas (con las opciones
  que ves y cuál recomiendas).
- Commitea lo que tengas si es coherente; **no** abras MR/PR.
- Termina explicando el bloqueo en 3 líneas.

## Nunca

- Mergear, aprobar tu propia MR/PR ni cerrar issues.
- Hacer push a la rama base, a `main`/`master` ni forzar el push (salvo el
  `--force-with-lease` que hace `tarea push` tras `tarea sync`).
- Tocar otros worktrees, otros repos ni la configuración del repo (protecciones, secretos, CI
  ajeno a la tarea).
- Añadir dependencias que el encargo no justifique; si hacen falta, justifícalas en la
  descripción.
- Escribir secretos en el código, en commits o en la descripción.
