# Tabla de contenido
1. [Definición](#1-definición)
2. [Términos](#2-términos)

# 1. Definición

Los términos que usan la aplicación, el Excel y esta documentación. Cuando una palabra aparece en `MAYÚSCULAS` es el
nombre de una columna del Excel.

# 2. Términos

| Término | Qué significa |
|---|---|
| **País de origen** | El país desde el que se expande la empresa (Colombia). Está en el Excel como referencia para normalizar, pero con `PESO` 0, así que no compite en el ranking. |
| **Dimensión** | Un grupo de variables que mide un mismo aspecto: Macroeconomía, Microeconomía, Libertad económica, Mercado de capitales y Sistema bancario. |
| **Variable** | Un indicador medido en cada país, por ejemplo Inflación (%). Pertenece a una sola dimensión. |
| **Medición** | El valor de una variable en un país y un año. |
| **Dirección** | Si en una variable es mejor un valor alto (`1`) o uno bajo (`-1`). |
| **Peso** | Un número de 0 a 1 que dice cuánto cuenta un país, una dimensión o una variable. En dimensiones y variables se reparte en proporción; en los países multiplica el total. |
| **Peso real** | Lo que pesa de verdad una variable en el índice: la proporción de su dimensión por su proporción dentro de la dimensión. |
| **Puntaje** | El valor de una variable llevado a una escala de 0 (el peor país del grupo) a 100 (el mejor). |
| **Total** | El promedio ponderado de los puntajes de las dimensiones de un país. |
| **Índice** | Total × peso del país. Ordena el ranking. |
| **Puesto** | El lugar de un país en el ranking, o en una variable, frente a los demás países con dato. |
| **Cobertura** (datos disponibles) | Qué parte del peso total del modelo tiene dato en un país. |
| **Escenario** | Cualquier Excel de `0-data/scenarios/`: unos datos con unos pesos. Su nombre dice qué es (`mas_peso_a_banca`…). |
| **default** | El escenario de partida, `0-data/scenarios/default.xlsx`. La app lo abre siempre y lo muestra de primero. |
| **Escenario base** | El escenario del que parte la simulación. Se escoge en la pestaña Simulación. |
| **Simulación sin guardar** | Los pesos movidos en la pestaña Simulación sobre el escenario base, todavía sin guardar. No está en ningún Excel; por eso siempre se ve en amarillo. Al guardarla se vuelve un escenario. |
| **Seleccionado** | El escenario base; en Configuración aparece en verde. |
| **Error** | Un problema del Excel que impide usarlo. Ver [Validaciones del Excel](Excel-Validations.md). |
| **Aviso** | Un problema del Excel que no impide usarlo, pero cambia el resultado (por ejemplo, una variable sin datos). |
