---
description: Implementa una tarea aprobada y coordina su revisión independiente.
agent: planner
---

Continúa la tarea del issue indicado en `$ARGUMENTS` según `AGENTS.md`,
`docs/workflow.md` y las instrucciones del Planner.

1. Acepta un único número positivo. Contrasta `tasks/TASK-<issue>.md`,
   la revisión aprobada, sus referencias, la base y el estado de Git.
   Exige `spec_commit` en `scope` y su correspondencia con la aprobación
   original. Si falta, vuelve a `/task` sin delegar ni preparar archivos.
   Comprueba solapamientos y recupera el último paso válido. Si falta
   aprobación o cambia el alcance, detente antes de delegar.
2. Aplica los apartados 2 y 3. Solicita «Permitir una vez» para cada
   delegación al Developer. Al terminar el Developer, delega automáticamente
   la revisión del cambio identificado, incluso con el informe pendiente.
   Si ya se inició, retómala. Cada rol solicita sus pruebas en su sesión.
   Verifica procedencia, identidad del cambio, imagen e integridad antes
   de dar por válidos los resultados.
3. Si solo falta CI, mantén `REVIEWING`. Exige autorización explícita para
   publicar el borrador y permisos puntuales según el apartado 5. Entrega
   `verify-ci` al Reviewer para contrastar ese mismo cambio.
4. Con `APPROVED` y CI satisfactoria, solicita aprobación final del HEAD.
   No modifiques ese commit para registrar la aprobación. Ante `REJECTED`
   vuelve al paso 2 dentro del límite de ciclos. Ante `BLOCKED` registra la
   causa y espera su resolución. Solo la persona autorizada integra el PR.
