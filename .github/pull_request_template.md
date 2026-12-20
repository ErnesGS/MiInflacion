## Resumen y trazabilidad

Describe qué entrega este PR y qué parte del issue cubre.

- **Issue vinculado** — `#NNN`
- **Ficha de tarea** — `tasks/TASK-NNN.md`
- **Revisión aprobada de la especificación y commit base** —
- **Commit inicial de la especificación** — SHA original y enlace a la ficha registrada, si corresponde.
- **Commit o diff revisado** —

## Criterios de aceptación

Añade una fila por criterio aplicable. Enlaza las pruebas o comprobaciones manuales y sus resultados. Si una comprobación queda pendiente, indícalo.

| Criterio | Resultado | Evidencia del Developer | Evidencia del Reviewer |
| -------- | --------- | ----------------------- | ---------------------- |
| `AC-XX`  |           |                         |                        |

## Revisión y aprobaciones

- **Aprobación de la especificación** — Persona, fecha y referencia a la aprobación de la revisión indicada.
- **Publicación del borrador** — Referencia a la autorización de la rama y el cambio publicados.
- **Pruebas Docker** — Enlaces a los informes independientes del Developer y del Reviewer, si aplican.
- **Veredicto del Reviewer** — `APPROVED`, `REJECTED` o `BLOCKED`, con referencia al informe.
- **Aprobación de la implementación revisada** — Persona, fecha y referencia a la aprobación del cambio revisado.
- **Cambios protegidos** — Indica si cambiaron el alcance, la especificación aprobada o las pruebas protegidas. Si hubo cambios, enlaza su aprobación previa.
- **Acuerdo del equipo**, cuando corresponda —
- **Revisión de otro integrante**, opcional —

## CI y comprobación antes de integrar

- **HEAD revisado del PR** —
- **Ejecución de CI e intento** — Enlace, SHA de la ejecución y SHA de integración temporal si se conoce.
- [ ] Pytest pasó en esa ejecución.
- [ ] Ruff pasó en esa ejecución.
- [ ] El cambio que se va a integrar coincide con el cubierto por las evidencias, el `APPROVED` del Reviewer, las aprobaciones humanas y la CI.

## Registro de cierre (si aplica)

Si este PR actualiza la ficha para registrar el cierre, enlaza el PR original y su ejecución de CI. Indica la fecha y el commit de integración del cambio.
