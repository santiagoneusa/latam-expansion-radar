# Tabla de contenido
1. [Definición](#1-definición)
2. [Validaciones generales](#2-validaciones-generales)
3. [Validaciones de paises, dimensiones y variables](#3-validaciones-de-paises-dimensiones-y-variables)
4. [Validaciones de mediciones](#4-validaciones-de-mediciones)
5. [Avisos](#5-avisos)
6. [Errores críticos](#6-errores-críticos)

# 1. Definición

`ExcelValidator` revisa cada Excel al cargarlo en Configuración (antes de guardarlo) y cada vez que la app lo usa. Si
se edita el archivo mientras la app está abierta, lo vuelve a revisar en el siguiente clic.

Hay dos niveles:

| Nivel | Qué pasa | Dónde se ve |
|---|---|---|
| **Error** | El archivo no se usa ni se guarda. La app lista todos los errores a la vez. | Recuadro rojo |
| **Aviso** | El archivo se usa, pero falta algo que cambia el resultado sin que se note. | Recuadro amarillo debajo de la cabecera |

Los códigos (`VG.1`, `VE.1`…) sirven para hablar de una regla; los mensajes de la app no los muestran.

# 2. Validaciones generales

**VG.1.** El archivo debe poder leerse como Excel (`.xlsx`). Si está dañado o es de otro tipo: «El archivo no se pudo
leer como Excel (.xlsx): puede estar dañado o no ser un Excel.»

**VG.2.** Deben existir las hojas `paises`, `dimensiones`, `variables` y `mediciones` (respetando minúsculas).

**VG.3.** Cada hoja debe tener sus columnas obligatorias (ver [Estructura del Excel](Excel-Structure.md)).

# 3. Validaciones de paises, dimensiones y variables

**VE.1.** `PAIS_ID`, `DIMENSION_ID` y `VARIABLE_ID` no pueden estar vacíos.

**VE.2.** `PAIS_ID`, `DIMENSION_ID` y `VARIABLE_ID` no se pueden repetir en su hoja.

**VE.3.** `PESO` debe ser un número de 0 a 1 en cada fila de las tres hojas.

**VE.4.** Al menos una dimensión debe tener `PESO` mayor que 0; si no, el índice no se puede calcular.

**VE.5.** Al menos un país debe tener `PESO` mayor que 0; si no, ningún país queda en el ranking.

**VE.6.** `DIRECCION` debe ser `1` (mayor es mejor) o `-1` (menor es mejor).

**VE.7.** Cada `DIMENSION_ID` de `variables` debe existir en `dimensiones`.

# 4. Validaciones de mediciones

**VM.1.** Cada `PAIS_ID` debe existir en `paises`.

**VM.2.** Cada `VARIABLE_ID` debe existir en `variables`.

**VM.3.** `PAIS_ID`, `VARIABLE_ID`, `AÑO` y `VALOR` no pueden estar vacíos, y `AÑO` y `VALOR` deben ser números.

**VM.4.** No puede haber dos filas con el mismo país, variable y año.

# 5. Avisos

No bloquean el archivo, pero dicen qué falta, porque la fórmula reparte su peso entre lo demás sin avisar:

**AV.1.** Una dimensión sin variables: su peso pasa a las demás dimensiones.

**AV.2.** Una dimensión con todas sus variables en peso 0: no cuenta.

**AV.3.** Una variable sin ninguna medición: no cuenta.

**AV.4.** Un país que compite (peso mayor que 0) sin ninguna medición: queda fuera del ranking.

Además, si en Simulación todos los pesos quedan en 0, la app avisa que ningún país queda en el ranking. Los datos
sueltos que faltan (un país sin una variable) no generan aviso: se ven en la columna «datos disponibles».

# 6. Errores críticos

Un error crítico impide revisar lo demás. Son **VG.1**, **VG.2** y **VG.3**: sin el archivo, una hoja o una columna,
las demás reglas no se pueden comprobar. Cuando ocurre uno:

1. Se detienen las validaciones siguientes.
2. La app muestra solo los errores críticos encontrados.
3. Al corregirlos y volver a cargar, aparecen los errores de contenido (VE y VM), si los hay, todos a la vez.

**Ejemplo:** si la hoja `mediciones` no tiene la columna `VALOR`, la app dice «A la hoja 'mediciones' le faltan las
columnas: VALOR.» y no revisa todavía si hay mediciones repetidas.
