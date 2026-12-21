---
description: Verifica y registra el cierre de una tarea integrada.
agent: planner
---

Comprueba el cierre de la tarea del issue indicado en `$ARGUMENTS` según
`AGENTS.md` y `docs/workflow.md`.

1. Acepta un único número positivo. Distingue el PR original del de cierre.
   Comprueba por criterio las dos aprobaciones, el permiso de publicación,
   el `APPROVED` y la CI del mismo cambio según `docs/workflow.md`, apartado 5.
2. Usa `pr-integration` para confirmar `MERGED` hacia `main`, `headRefOid`,
   `mergeCommit.oid` y `mergedAt`. Verifica la CI original o contrasta el resultado
   conservado según el apartado 5 si GitHub ya no expone la asociación.
   Compara la base aprobada con el commit integrado mediante `diff`.
   Si falta un commit, pide autorización explícita para `fetch-main`
   antes de repetir. Si falta evidencia, conserva la tarea pendiente.
3. Con autorización, prepara o retoma `issue-<n>-cierre` desde `origin/main`
   actualizado. Conserva las secciones 1 y 2, también en fichas históricas.
   Registra el commit de especificación original si existe, incluso tras
   squash o rebase. No ejecutes `commit-spec` al cerrar. Solicita por
   separado la publicación del borrador y los permisos de cada operación.
   Reutiliza el PR de seguimiento si existe y contrasta su propia CI con
   `verify-ci`. Confirma el cierre al verificarse el registro en `main`.
