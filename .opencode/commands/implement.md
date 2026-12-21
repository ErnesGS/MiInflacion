---
description: Implementa una tarea aprobada y coordina su revisión independiente.
agent: planner
---

Continúa la tarea del issue indicado en `$ARGUMENTS` según `AGENTS.md`,
`docs/workflow.md` y las instrucciones del Planner.

1. Acepta un único número positivo. Comprueba ficha, aprobación, rama,
   `scope`, cambios previos y avisos. Recupera el último paso válido según
   los apartados 1 y 2. Si falta el registro, vuelve a `/task`.
2. Sigue el apartado 3. Delega al Developer con permiso puntual solo si
   hace falta. Al terminar, inicia la revisión independiente automáticamente.
   Usa las entregas directas y recupera solo la evidencia pendiente.
3. Si la revisión local es favorable y falta la CI, pide autorización
   específica para el borrador. Sigue el apartado 5 hasta el veredicto del
   Reviewer y la aprobación humana final del SHA. La integración es humana.
