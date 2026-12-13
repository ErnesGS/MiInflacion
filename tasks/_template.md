# TASK-XXX — Título de la tarea

Sustituye `XXX` por el número del issue de GitHub. Consulta el [flujo de trabajo](../docs/workflow.md) para registrar las transiciones, las comprobaciones y el cierre.

- **Estado** — `DRAFT`.
- **Issue** —
- **Asignación y colaboradores**, si se conocen —
- **Avisos de inicio en GitHub** — Referencias a los comentarios y a las partes del trabajo comunicadas.
- **Ramas de trabajo y commit base de la especificación** —
- **Hito u objetivo relacionado** —
- **Requisitos académicos `ACA-…`**, cuando correspondan —

## 1. Especificación

- **Revisión** — `R1`.

### Petición y objetivo

Enlaza la petición original y describe el resultado que debe obtenerse.

### Contexto

Añade las decisiones, documentos y páginas de referencia necesarios para esta tarea.

### Alcance

- **Incluido** —
- **Fuera de alcance** —
- **Archivos o rutas autorizados** —
- **Especificaciones y pruebas aprobadas que deben conservarse** —

### Criterios de aceptación

Asigna un identificador `AC-xx` a cada criterio. Incluye la comprobación de documentación del código cuando la tarea cree o modifique código.

| ID | Resultado esperado | Cómo se comprueba y qué evidencia se guarda |
| --- | --- | --- |
| `AC-01` | Describe un resultado observable. | Indica la prueba o los pasos de la comprobación manual y el resultado que se debe registrar. |
| `AC-02` | El código nuevo o modificado se puede entender con ayuda de los comentarios y docstrings necesarios, según `AGENTS.md`. | El Reviewer inspecciona el diff y verifica que quedan claros el propósito de los bloques y funciones, el significado de las variables y los supuestos relevantes. Registra los archivos y líneas revisados. |

### Plan y riesgos

- **Pasos de implementación** —
- **Riesgos, supuestos y dependencias** —

### Plan de pruebas

Incluye solo los casos necesarios para comprobar los criterios. Indica los casos límite y las tolerancias cuando proceda.

| Caso y criterio | Entradas o datos de prueba | Resultado esperado y, si procede, tolerancia |
| --- | --- | --- |
| `P-01` / `AC-01` | | |

## 2. Aprobación de la especificación

- **Persona y fecha** — Pendiente.
- **Revisión y referencia al contenido aprobado** — Pendiente.
- **Referencia a la aprobación** — Pendiente.

Registra las evidencias posteriores en las siguientes secciones. Si se propone una nueva revisión, conserva la especificación aprobada mientras se decide sobre el cambio.

## 3. Resultado de implementación

- **Ejecución autorizada y número de ciclo** —
- **Resumen y archivos afectados** —
- **Commit o diff que identifica el cambio**, incluidos los archivos nuevos cuando proceda —
- **Comandos y comprobaciones ejecutados, con sus resultados reales** —
- **Incidencias, desviaciones y correcciones** —
- **Cambios de alcance, criterios o pruebas y referencia a su nueva aprobación**, si corresponde —
- **Último estado válido y condición para reanudar**, si hay un bloqueo —

## 4. Revisión independiente

| Criterio | Resultado del Developer y evidencia | Resultado del Reviewer y evidencia |
| --- | --- | --- |
| `AC-xx` | Pendiente. | Pendiente. |

- **Revisión de la especificación y commit o diff comprobado** —
- **Comprobaciones independientes y resultados reales** —
- **Hallazgos y comprobaciones pendientes** —
- **Veredicto del Reviewer** — Pendiente. Registrar `APPROVED`, `REJECTED` o `BLOCKED` y la referencia al informe.

## 5. Aprobación final y cierre

- **Aprobación humana de la implementación revisada** — Persona, fecha, referencia al cambio revisado y a la aprobación.
- **PR vinculados al issue** — Referencias a los PR y a las revisiones del cambio que cubren.
- **Revisión del PR por otros integrantes**, si se solicita — Referencia y observaciones.
- **CI** — Ejecución, revisión comprobada y resultados de pytest y Ruff.
- **Integración** — Fecha y commit integrado.
- **Evidencias adicionales o ficha de entrega académica**, si corresponde —
- **Aprendizajes que convenga conservar** —
