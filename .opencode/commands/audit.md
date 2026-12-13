---
description: Audita una tarea frente a su especificación aprobada.
agent: planner
---

Audita en solo lectura la tarea del issue indicado en `$ARGUMENTS` según
`docs/workflow.md`.

1. Localiza `tasks/TASK-<issue>.md`. Identifica la revisión aprobada, el
   commit base, las rutas autorizadas, los criterios y las pruebas protegidas.
2. Contrasta la ficha con Git y con el PR disponible. Distingue las
   comprobaciones del Developer, las independientes del Reviewer y las de
   CI. Identifica a qué revisión de la especificación y a qué cambio
   corresponde cada evidencia.
3. Verifica las referencias a las dos aprobaciones humanas, su fecha y
   quién las dio. Señala cambios fuera de alcance y modificaciones
   posteriores que puedan invalidar una revisión, una aprobación o una
   comprobación. Indica qué referencias no se pudieron verificar.
4. Resume por criterio qué se cumple, qué se incumple y dónde falta
   evidencia. Cita las referencias y las comprobaciones pendientes.

Limita el comando a la consulta y al informe de hallazgos.
