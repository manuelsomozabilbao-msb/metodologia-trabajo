## Tareas en worktrees (TASK.md)

Si en la raíz del directorio de trabajo existe `TASK.md`, esta sesión es una tarea aislada en un git worktree:

- Lee `TASK.md` al empezar, antes de cualquier otra cosa, y trátalo como el contexto de la tarea.
- Trabaja solo dentro de este directorio. No toques el repositorio principal ni otros worktrees de `.worktrees/`.
- No cambies de rama aquí: una tarea = una rama.
- Mantén `TASK.md` al día: añade hallazgos y decisiones cuando se produzcan, y actualiza **Estado** y **Próximos pasos** al cerrar cada bloque de trabajo. Si el objetivo se concreta durante la conversación, reescribe la sección Objetivo.
- Haz commits pequeños y descriptivos en la rama actual. No hagas push salvo que te lo pida (el push se hace con `tarea push`).
- Las pruebas de referencia son las del CI del remoto (GitLab CI o GitHub Actions). En local, ejecuta las rápidas antes de commitear. Anota en `TASK.md` el resultado del último pipeline: en GitHub consúltalo tú (`gh pr checks`, `gh run view --log-failed`); en GitLab, cuando te lo pase.
- Si `TASK.md` tiene `Spec: S-n`, lee esa spec (enlazada desde `docs/tracking/SPECS.md`) y trabaja contra sus criterios de aceptación: lo que no pide la spec no se hace, y su *fuera de alcance* manda. Cuando todos los criterios pasen, anota el resultado en la sección *Verification* de la spec y su estado en `SPECS.md` dentro de esta misma rama, para que entre con la MR/PR.
- Si el trabajo pide tocar algo fuera del alcance de la tarea, no lo hagas: propónlo como tarea aparte y anótalo en `TASK.md`.

