---
description: Verifica y registra el cierre de una tarea integrada.
agent: planner
---

Comprueba el cierre de la tarea del issue indicado en `$ARGUMENTS` según
`AGENTS.md` y `docs/workflow.md`.

1. Localiza `tasks/TASK-<issue>.md`. Comprueba la revisión aprobada de la
   especificación y la evidencia de cada criterio obligatorio.
2. Verifica las aprobaciones explícitas del usuario sobre la especificación
   y sobre la implementación revisada, el `APPROVED` del Reviewer y los
   resultados satisfactorios de pytest y Ruff en la CI.
3. Confirma la integración mediante el PR vinculado al issue y verifica que
   las evidencias, las aprobaciones y la CI corresponden al cambio integrado.
   Si se utilizó *squash* o *rebase*, contrasta el contenido pertinente. Si
   falta evidencia o un cambio posterior invalida alguna comprobación, deja
   la tarea pendiente y señala qué debe resolverse.
4. Si se cumplen las condiciones, prepara el registro de cierre cuando esté
   autorizado. Usa una rama de seguimiento desde `main` actualizado y un PR
   que solo actualice la ficha, según `docs/workflow.md`. Registra la fecha de
   integración y las referencias al PR original, al commit integrado y a la
   CI. Verifica el cierre cuando ese registro quede integrado en `main`.
