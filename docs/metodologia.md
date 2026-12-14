# Metodología de MiInflación

## 1. Qué estima MiInflación

MiInflación estima cuánto cambia el coste de mantener una **cesta constante** entre dos meses. Los importes de gasto que introduce el hogar describen su cesta de referencia. Los índices nacionales del IPC permiten estimar el cambio de precios de cada grupo incluido en esa cesta.

La estimación se refiere a los seis grupos incluidos en el MVP. El gasto real del hogar también depende de las cantidades, los productos y los precios concretos de sus compras.

## 2. Fuente y grupos seleccionados

La referencia actual es la tabla 76125 del INE, de ámbito nacional, periodicidad mensual y base 2025. Silver conserva `Índice`, `Variación mensual`, `Variación anual` y `Variación en lo que va de año`. El análisis de niveles del IPC usa `Índice`. Las tasas publicadas describen variaciones y se identifican por su medida. [Tabla 76125 del INE](https://www.ine.es/jaxiT3/Tabla.htm?t=76125) · [Esquema de Silver](../data/README.md#qué-contiene-silver) · [Prueba del esquema de Silver](../tests/test_ipc_silver.py)

El equipo ha acordado utilizar estos seis grupos de la clasificación ECOICOP ver. 2:

| Código | Grupo de consumo |
| --- | --- |
| `01` | Alimentos y bebidas no alcohólicas |
| `02` | Bebidas alcohólicas y tabaco |
| `04` | Vivienda, agua, electricidad, gas y otros combustibles |
| `07` | Transporte |
| `09` | Actividades recreativas, deporte y cultura |
| `11` | Restaurantes y servicios de alojamiento |

El cuaderno `notebooks/01_eda_ipc.ipynb` reconoce `011` como una presentación alternativa del código `11`.

## 3. Comparabilidad y calidad de los datos

Cada índice se identifica por ámbito, código del grupo, mes y base. El análisis exploratorio comprueba la cobertura mensual, distingue los meses ausentes de los registros con valores inválidos y señala observaciones repetidas. Cuando varias filas comparten la misma clave, el cuaderno deja esa observación pendiente de revisión.

La muestra exploratoria de enero de 2025 a octubre de 2026 se conserva en la revisión de referencia de la actividad 1. La cobertura que ofrecerá el MVP se decidirá tras validar las series disponibles. [Ficha de la entrega](entregas/01_python.md#enlaces-y-evidencias)

## 4. Decisiones pendientes para el cálculo del MVP

- Fijar el mes de referencia al que corresponden los importes de gasto y cómo se usan para ponderar cada grupo.
- Formalizar el cálculo de la variación total y cómo se expresará la contribución de cada grupo en el resultado.
- Definir el tratamiento de importes vacíos o iguales a cero, presupuestos sin gasto y meses con índices ausentes.
- Establecer qué períodos pueden compararse cuando cambie la base, la clasificación o la cobertura de una serie.

Las reglas que apruebe el equipo se incorporarán aquí con ejemplos reproducibles que permitan comprobar el resultado total y el desglose por grupo.
