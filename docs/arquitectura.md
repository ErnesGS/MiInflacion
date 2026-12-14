# Arquitectura de MiInflación

## 1. Punto de partida

El cuaderno `notebooks/01_eda_ipc.ipynb` descarga por HTTP el CSV oficial de la tabla mensual 76125 del INE. La extracción puede guardarse como Bronze en `data/raw/`. Si falla la descarga, se puede usar la copia local de Bronze como respaldo. El cuaderno prepara el CSV fechado de Silver en `data/silver/` y conserva las cuatro medidas de la tabla para los grupos seleccionados. [Flujo de datos y reproducción](../data/README.md) · [Generación automatizada de Silver](../.github/workflows/ci.yml)

La actividad 2 parte del Silver existente para diseñar la carga SQL y una capa Gold consultable. El contrato de Gold y sus controles se definirán en esa actividad. [Hitos académicos](roadmap.md)

## 2. Flujo propuesto para el MVP

```mermaid
flowchart LR
    A["CSV mensual del INE"] --> R["Extracción Bronze"]
    M["Copia Bronze de respaldo"] --> R
    R --> S["Silver por grupo, mes y medida"]
    S --> B["Preparación de series para el MVP"]
    B --> D["Cálculo sobre una cesta constante"]
    C["Gastos por categoría y períodos elegidos"] --> D
    D --> E["Variación estimada y contribuciones por categoría"]
```

- **Preparación de series.** Selecciona los grupos del IPC acordados en `metodologia.md`. Identifica la categoría, el período y la medida de cada serie y comprueba qué comparaciones están disponibles.
- **Entrada de la aplicación.** Muestra las categorías correspondientes a los grupos acordados y recoge los importes de gasto y los períodos elegidos.
- **Cálculo.** Combina los datos introducidos con las series correspondientes. Conviene mantener el cálculo separado de la interfaz para poder verificarlo con ejemplos reproducibles.
- **Presentación.** Muestra la variación estimada del coste de la cesta y el desglose de contribuciones. Si faltan datos necesarios para calcular el resultado, informa de qué categoría o período impide completar la comparación.

## 3. Decisiones de diseño pendientes

- Cobertura que ofrecerá el MVP para los grupos seleccionados y política de actualización de las series.
- Modelo y contrato de Gold, motor de la base y forma de suministrar las series preparadas al MVP.
- Tecnología de la aplicación web y tratamiento de los importes introducidos por el usuario.
- Reglas para comparar períodos y categorías cuando cambie la base, la clasificación o la cobertura de las series. Las decisiones de cálculo se documentarán en `metodologia.md`.
