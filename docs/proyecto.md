# MiInflación

## 1. Objetivo

MiInflación es un proyecto transversal del Máster de Data Science e IA. Su objetivo es estimar cuánto habría cambiado el coste de mantener una cesta de consumo personalizada entre dos períodos. Parte de los gastos que introduce el usuario por categoría y de los índices oficiales del IPC del Instituto Nacional de Estadística (INE).

El IPC general resume la evolución de los precios de una cesta representativa. Un hogar puede dedicar al alquiler, la alimentación o el transporte proporciones distintas de las de esa cesta. MiInflación permite explorar cómo influye esa distribución del presupuesto en la variación estimada del coste de mantener sus hábitos de consumo.

## 2. Usuarios y caso de uso

El producto se dirige a hogares, estudiantes y particulares que quieren entender la evolución de su presupuesto. Por ejemplo, una persona introduce cuánto destina mensualmente a alimentación, vivienda, transporte y ocio. Selecciona los períodos que quiere comparar y consulta cuánto habría variado el coste de mantener esa cesta y qué categorías explican la mayor parte del cambio.

La estimación supone una **cesta constante** y utiliza índices agregados por categoría. El gasto real también depende de los productos y cantidades que se compran y de los precios concretos que se pagan.

## 3. Alcance del MVP

El MVP es una aplicación web que permite:

1. Introducir manualmente los gastos mensuales por categoría.
2. Elegir los períodos de comparación entre los disponibles.
3. Consultar la variación porcentual estimada del coste de la cesta.
4. Ver un gráfico con la contribución de cada categoría al resultado.

Quedan fuera del MVP la conexión con cuentas bancarias, el reconocimiento de tickets, las predicciones de inflación, las recomendaciones automáticas y el seguimiento continuo de gastos.

## 4. Datos y decisiones pendientes

El producto utiliza series históricas mensuales del IPC del INE y los importes introducidos por el usuario. Antes de cerrar el diseño, el equipo debe validar la cobertura de las series, su compatibilidad entre períodos y la correspondencia entre las categorías del formulario y las del INE. El tratamiento de los importes introducidos, incluido si se conservarán, queda pendiente de decisión.

`metodologia.md` recogerá las reglas de cálculo y el tratamiento de cambios de base o clasificación cuando el equipo los apruebe.

## 5. Validación del MVP

La demostración debe permitir completar el recorrido desde la entrada de gastos hasta la lectura del resultado y su desglose. La validación incluye comprobar los cálculos con ejemplos reproducibles y observar si los usuarios entienden qué significa la estimación y qué categorías explican el cambio.
