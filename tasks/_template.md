# TASK-XXX — Título de la tarea

Sustituye `XXX` por el número del issue de GitHub. Consulta el [flujo de trabajo](../docs/workflow.md) para registrar las transiciones, las comprobaciones y el cierre.

Issue: #XXX

- **Estado** — `DRAFT`.
- **Asignación y colaboradores**, si se conocen —
- **Avisos de inicio en GitHub** — Referencias a los comentarios y a las partes del trabajo comunicadas.
- **Ramas de trabajo** —
- **Hito u objetivo relacionado** —
- **Requisitos académicos `ACA-…`**, cuando correspondan —

## 1. Especificación

Revisión: R1

Rama Git: issue-XXX-descripcion

Base Git: <SHA completo del commit de partida>

### Petición y objetivo

Enlaza la petición original y describe el resultado que debe obtenerse.

### Contexto

Añade las decisiones, documentos y páginas de referencia necesarios para esta tarea.

### Alcance

- **Incluido** —
- **Fuera de alcance** —
- **Archivos autorizados** — Sustituye el ejemplo por los archivos exactos de producto. Incluye origen y destino de renombres. Conserva una única línea JSON con este prefijo.

Rutas Git: ["data/README.md"]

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

Persona: <nombre>

Fecha: <AAAA-MM-DD>

Revisión aprobada: R1

Referencia a la aprobación: <referencia verificable a la aprobación explícita en la conversación>

## 3. Resultado de implementación

- **Commit inicial de la especificación** — Anota el SHA verificado por `scope` después de registrar la ficha.
- **Ejecución autorizada y número de ciclo** —
- **Resumen y archivos afectados** —
- **Commit o diff que identifica el cambio**, incluidos los archivos nuevos cuando proceda —
- **Comandos y comprobaciones ejecutados, con sus resultados reales** —
- **Evidencia Docker del Developer**, si aplica — Ciclo y JSON final con HEAD, `sha256`, `review_sha256`, imagen y resultados.
- **Incidencias, desviaciones y correcciones** —
- **Cambios de alcance, criterios o pruebas y referencia a su nueva aprobación**, si corresponde —
- **Último estado válido y condición para reanudar**, si hay un bloqueo —

## 4. Revisión independiente

| Criterio | Resultado del Developer y evidencia | Resultado del Reviewer y evidencia |
| --- | --- | --- |
| `AC-xx` | Pendiente. | Pendiente. |

- **Revisión de la especificación y commit o diff comprobado** —
- **Comprobaciones independientes y resultados reales** —
- **Evidencia Docker del Reviewer**, si aplica — Ciclo, JSON final independiente y correspondencia con el cambio revisado.
- **Hallazgos y comprobaciones pendientes** —
- **Resultado local en REVIEWING** — Criterios, diff, incidencias y CI pendiente.
- **Autorización de publicación del borrador** — Persona, fecha, referencia, rama y cambio autorizado. Separar de los permisos puntuales de OpenCode.
- **Borrador y CI** — Al cerrar, conserva el enlace del PR y el JSON de `verify-ci` con HEAD, base, ejecución, intento y trabajos. Indica el SHA probado si se conoce.
- **Veredicto del Reviewer** — Pendiente. Registrar `APPROVED`, `REJECTED` o `BLOCKED` y la referencia al informe.

## 5. Aprobación final y cierre

- **Aprobación humana de la implementación revisada** — Persona, fecha, referencia al cambio revisado y a la aprobación.
- **PR vinculados al issue** — Referencias a los PR y a las revisiones del cambio que cubren.
- **Revisión del PR por otros integrantes**, si se solicita — Referencia y observaciones.
- **Confirmación previa al merge humano** — El HEAD coincide con la CI, el veredicto y la aprobación final.
- **Integración** — Fecha y commit integrado.
- **Evidencias adicionales o ficha de entrega académica**, si corresponde —
- **Aprendizajes que convenga conservar** —
