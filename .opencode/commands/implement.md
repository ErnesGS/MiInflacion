---
description: Implementa una tarea aprobada y coordina su revisión independiente.
agent: planner
---

Continúa la tarea del issue indicado en `$ARGUMENTS` según `AGENTS.md`,
`docs/workflow.md` y las instrucciones del Planner.

1. Abre `tasks/TASK-<issue>.md`. Comprueba la rama, el commit base, el estado
   de Git y la aprobación de la revisión exacta. Si falta aprobación,
   solicítala y detente antes de delegar. Si hay que cambiar el alcance,
   los criterios o las pruebas protegidas, pide una nueva aprobación antes
   de continuar con la parte afectada. Un issue sin asignar puede
   implementarse con la aprobación correspondiente.
2. Antes de delegar o reanudar, consulta la ficha, Git, los avisos del issue
   y las ramas o PR disponibles. Señala posibles solapamientos y qué quedó
   pendiente de verificar. Comprueba qué resultados anteriores siguen
   vigentes y continúa desde el último paso válido. Si la implementación
   sigue vigente y falta la revisión, retoma la revisión.
3. Delega al Developer el trabajo de implementación pendiente. Cuando
   corresponda revisar, entrega al Reviewer la especificación aprobada, el
   commit base, el diff y las evidencias del Developer. Espera el informe
   efectivo de cada subagente. Comprueba de qué sesión procede antes de
   registrarlo y avanzar.
4. Actúa según el veredicto y el procedimiento de `docs/workflow.md`.
   - `APPROVED`. Presenta los cambios y la evidencia por criterio. Solicita
     aprobación humana explícita de la implementación revisada y espera.
   - `REJECTED`. Coordina las correcciones dentro del alcance aprobado y
     solicita una nueva revisión. Respeta el límite de ciclos del flujo
     de trabajo.
   - `BLOCKED`. Registra la causa, la evidencia disponible y lo pendiente.
     Pide intervención humana cuando corresponda y espera a que se resuelva
     la causa antes de repetir una delegación que dependa de ella.
