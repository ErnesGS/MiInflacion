---
description: Prepara la especificación de un issue para aprobación.
agent: planner
---

Prepara el borrador de la tarea para el issue indicado en `$ARGUMENTS`.
Sigue `AGENTS.md` y `docs/workflow.md`.

1. Acepta un único número positivo. Consulta `issue-view` y los avisos,
   comprueba rama, base y cambios previos. La asignación es opcional.
   Antes de editar, prepara o retoma la rama con autorización por operación.
2. Prepara la ficha según la plantilla y el apartado 1 del flujo. Define
   revisión, rama, base, rutas, criterios, pruebas y referencias académicas.
   Si cambia una especificación registrada, conserva su rama y crea otra.
3. Presenta el plan y espera la aprobación explícita. Completa la sección 2,
   ejecuta `scope` y presenta la ficha exacta, la rama, la base y el token.
   Con «Permitir una vez» ejecuta `commit-spec <token>`. Si falta el permiso,
   mantén `AWAITING_APPROVAL`. Verifica `spec_commit` con `scope` y conserva el
   SHA en el seguimiento, fuera de las secciones protegidas. Si ya hay un
   registro válido, compruébalo sin repetir el commit.
4. Termina sin delegar. La ejecución empieza con `/implement`.
