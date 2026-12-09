# delegar: una tarea que hace Claude solo y me deja una MR/PR en draft

Cuarta pieza de la metodología. Una tarea **bien definida** (o una spec `S-n`) la lleva un agente
en segundo plano, en su propia rama: criterios → código → tests → **juez** → MR/PR en draft.
Yo solo intervengo al final, para aprobar o pedir cambios.

| Fichero | Qué es |
|---|---|
| `SKILL.md` | La skill `/delegar`: el ciclo completo, cuándo bloquearse y lo que nunca hace |
| `agents/juez.md` | Subagente revisor de solo lectura, con contexto limpio: diff contra criterios → `APROBADO` / `CAMBIOS` (máx. 3 rondas) |

Se apoya en **tarea** (worktree, `TASK.md`, `tarea push`) y, si hay spec, en **spec-plan** y
**tracking** (`SPECS.md`).

## ¿Delego o no?

```
¿Puedo escribir 3–7 criterios comprobables?
  ├─ no  → tarea nueva (persona en el bucle) hasta que se concrete
  └─ sí  → ¿es una sola pieza?
             ├─ sí → delegar
             └─ no → spec-plan primero (P-n → S-n) y delegar cada S-n
```

## Cómo se usa

### Desde una sesión abierta (lo normal)

Estás trabajando y dices **"delega esto"** (o "delega la S-3", "esto que lo haga otro agente").
Tu sesión, que ya tiene el contexto, redacta el encargo (objetivo, ficheros relevantes, criterios,
fuera de alcance), te lo enseña con el nombre de la rama y, con tu OK, lanza `tarea delegar`.
Tú sigues con lo tuyo.

### Desde la terminal

```bash
tarea delegar fix/fechas "Las fechas del informe salen en UTC; deben salir en Europe/Madrid"
tarea delegar feat/export @encargo.md      # encargo largo en un fichero
tarea delegar feat/s3 S-3                  # implementa la spec S-3
```

Crea la tarea (worktree + `TASK.md` con el encargo y `Estado: delegada`) y lanza
`claude --bg --permission-mode auto "/delegar"` dentro de ella.

### En la nube (portátil cerrado; solo repos de GitHub)

Desde claude.ai/code, la app móvil o una terminal interactiva (`claude --cloud "…"`), con el repo
seleccionado:

```
/delegar <encargo con objetivo, criterios y fuera de alcance>
```

Requisito: la skill y el juez tienen que estar **dentro del repo**, porque en la nube no existe
`~/.claude`:

```bash
mkdir -p .claude/skills .claude/agents
cp -R "$HOME/Documents/src/Metodologia_Trabajo/delegar" .claude/skills/delegar
rm -rf .claude/skills/delegar/agents && cp "$HOME/Documents/src/Metodologia_Trabajo/delegar/agents/juez.md" .claude/agents/
```

### Seguimiento y revisión

- `claude agents` — sesiones en segundo plano (attach, logs, stop).
- `tarea lista` — la columna ESTADO dice `delegada` → `en curso` → `en revisión` | `bloqueada`.
- Al terminar: revisar la MR/PR (su descripción trae criterios, veredicto del juez y riesgos).
  Aprobar y mergear es siempre cosa mía. Para pedir cambios: `tarea abrir <rama>` y retomar.
- `bloqueada`: las preguntas están en *Próximos pasos* de `TASK.md`; respondo con
  `tarea abrir <rama>`.

## Límites

- En local, la sesión necesita el ordenador encendido (sobrevive a cerrar la terminal).
- En la nube no hay `tarea` ni `TASK.md`: las notas van en la descripción de la PR.
- La nube no hace push a GitLab: para repos de GitLab, solo modo local.
