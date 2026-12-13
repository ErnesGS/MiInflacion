---
description: Resume el estado actual del proyecto MiInflación.
agent: planner
---

Resume en solo lectura el estado actual de MiInflación según
`docs/workflow.md`.

Usa `/status` sin argumentos. Si hay texto adicional entre las marcas al
final de esta petición, indica la forma de uso y termina.

1. Consulta la rama activa, el estado de Git y los commits recientes.
   Resume los cambios registrados y el trabajo local pendiente.
2. Lee `docs/roadmap.md` y las fichas `tasks/TASK-*.md`. Usa los estados del
   flujo de trabajo. Consulta también los issues, sus avisos de inicio, las
   ramas y los PR cuando haya referencias disponibles. Un issue sin asignar
   puede tener trabajo en curso.
3. Distingue lo que figura en la ficha de lo que puedes corroborar en Git o
   GitHub. Señala discrepancias, aprobaciones pendientes, bloqueos y el
   siguiente hito. Indica qué quedó por verificar.

Presenta un resumen breve con las referencias que lo respaldan. Limita el
comando a la consulta.

Texto adicional recibido — «$ARGUMENTS»
