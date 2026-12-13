---
description: Prepara la especificación de un issue para aprobación.
agent: planner
---

Prepara el borrador de la tarea para el issue indicado en `$ARGUMENTS`.
Sigue `AGENTS.md` y `docs/workflow.md`.

1. Comprueba el número del issue, la rama, el estado de Git y el commit base.
   Prepara la ficha aunque el issue esté sin asignar. Registra los
   colaboradores cuando estén identificados. Si falta información que afecte
   al alcance, pídela al usuario.
2. Usa `tasks/_template.md` para definir el objetivo, el alcance, las rutas
   autorizadas y los criterios de aceptación. Identifica las especificaciones
   y pruebas protegidas. Vincula los requisitos académicos `ACA-…` cuando
   correspondan.
3. Define el plan de pruebas según `docs/workflow.md`. Incluye los casos
   asociados a cada criterio, sus entradas y resultados esperados, y los
   casos límite y tolerancias cuando proceda.
4. Presenta el plan y pide aprobación explícita. Si existe una revisión
   aprobada, conserva su contenido mientras el usuario evalúa la propuesta.
   Tras la aprobación, registra la persona, la fecha y las referencias al
   contenido exacto y a la aprobación.
5. Termina tras la planificación. La implementación empieza por separado
   con `/implement <issue>`.
