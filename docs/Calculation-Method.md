# Tabla de contenido
1. [Definición](#1-definición)
2. [Paso a paso](#2-paso-a-paso)
   - [2.1 El dato de cada país](#21-el-dato-de-cada-país)
   - [2.2 Normalizar a 0-100](#22-normalizar-a-0-100-min-max)
   - [2.3 Puntaje de cada dimensión](#23-puntaje-de-cada-dimensión)
   - [2.4 Puntaje total](#24-puntaje-total)
   - [2.5 Índice y ranking](#25-índice-y-ranking)
3. [Cómo se combinan los pesos](#3-cómo-se-combinan-los-pesos)
4. [La simulación](#4-la-simulación)
5. [Datos que faltan](#5-datos-que-faltan)
6. [Límites del método](#6-límites-del-método)

# 1. Definición

Este documento explica, paso a paso, cómo el radar convierte los datos del Excel en un ranking, qué hace la
simulación con los pesos y qué tan confiable es comparar países así. El código está en `1-src/RadarIndex.py` y
`1-src/ScenarioManager.py`. Los números de ejemplo salen de `0-data/validated/default.xlsx`, con el último año
disponible. Los términos están en el [Glosario](Glossary.md) y las hojas y columnas en
[Estructura del Excel](Excel-Structure.md).

Cada variable se pone en una escala de 0 a 100 frente a los demás países. Después se promedia con pesos dentro de su
dimensión, las dimensiones se promedian con pesos para dar un total, y el total se multiplica por el peso del país.
Todos los pesos van de 0 a 1.

# 2. Paso a paso

## 2.1 El dato de cada país

Para cada país y variable se toma el valor más reciente de `mediciones`, hasta el año elegido arriba en la app
(«Último disponible» toma el más reciente que haya).

## 2.2 Normalizar a 0-100 (min-max)

Las variables vienen en unidades distintas (dólares, %, puntos), así que se llevan a la misma escala:

```text
puntaje = (valor − mínimo) / (máximo − mínimo) × 100
```

El mínimo y el máximo son los de todos los países con dato, **incluido el país de origen**: aunque no compite, sirve
de referencia. Si en la variable es mejor un valor bajo (`DIRECCION = -1`), el puntaje se invierte: `100 − puntaje`.

> **Ejemplo.** En Cartera vencida (%), lo mejor es un valor bajo. El mínimo es 1.46 (República Dominicana) y el máximo
> 5.05 (Colombia). México tiene 2.16: (2.16 − 1.46) / (5.05 − 1.46) × 100 = 19.5, invertido da **80.5**.

El puntaje dice dónde queda un país **entre los demás**, no si el valor es bueno o malo en absoluto: 100 es el mejor del
grupo y 0 el peor.

## 2.3 Puntaje de cada dimensión

Es el promedio ponderado de los puntajes de sus variables, con el `PESO` de cada variable:

```text
dimensión = Σ (peso de la variable × puntaje) / Σ (pesos de las variables con dato)
```

> **Ejemplo.** Sistema bancario de México:
>
> | Variable | Puntaje | Peso | Aporte |
> |---|---:|---:|---:|
> | Cartera vencida (%) | 80.5 | 0.20 | 16.10 |
> | Adultos con cuenta financiera (%) | 80.3 | 0.20 | 16.05 |
> | ROE del sistema bancario (%) | 62.9 | 0.30 | 18.88 |
> | Activos de los 5 mayores bancos (%) | 48.1 | 0.15 | 7.21 |
> | Margen de interés neto (%) | 27.7 | 0.15 | 4.15 |
> | **Total** | | **1.00** | **62.4** |

## 2.4 Puntaje total

Es el promedio ponderado de las dimensiones, con el `PESO` de cada dimensión:

```text
total = Σ (peso de la dimensión × puntaje de la dimensión) / Σ (pesos de las dimensiones con dato)
```

> **Ejemplo.** México: Macroeconomía 65.4 × 0.25 + Microeconomía 62.1 × 0.15 + Libertad económica 76.2 × 0.20 +
> Mercado de capitales 74.6 × 0.15 + Sistema bancario 62.4 × 0.25 = **67.7**.

## 2.5 Índice y ranking

```text
índice = total × peso del país
```

El `PESO` del país va de 0 a 1: con 1 el país compite con todo su puntaje; con 0.5, con la mitad. Con 0 sale del
ranking, como Colombia, que es el país de origen. El ranking ordena por índice, y los países empatados comparten
puesto.

# 3. Cómo se combinan los pesos

¿Se multiplican todos los pesos? No como «peso del país × peso de la dimensión × peso de la variable × puntaje» con los valores tal cual. Los
pesos de las dimensiones y de las variables se usan como **proporciones**: cada uno se divide entre la suma de su
nivel. Por eso el peso real de una variable en el total es:

```text
peso real de la variable = (peso de la dimensión / suma de pesos de las dimensiones)
                         × (peso de la variable / suma de pesos de las variables de su dimensión)
```

> **Ejemplo.** ROE del sistema bancario: (0.25 / 1.00) × (0.30 / 1.00) = **7.5 %** del total.

El peso del país es lo único que multiplica directamente, y lo hace al final, sobre el total.

Consecuencias:

- **Solo importan las proporciones.** Que las cinco dimensiones pesen 1, 1, 1, 1, 1 da el mismo resultado que si
  pesan 0.2 cada una. Las sumas no tienen que dar 1.
- **Cada dimensión reparte su propio peso entre sus variables.** Una dimensión con 3 variables y otra con 5 pesan lo
  mismo si tienen el mismo peso; las variables de la primera valen más cada una.
- **Subir el peso de una variable solo le quita peso a las variables de su misma dimensión**, no a las de otras.

# 4. La simulación

La pestaña Simulación cambia los pesos de una copia de las tablas (`ScenarioManager.apply_weights`) y vuelve a correr
todo el cálculo con ella. El Excel no se toca hasta que se guarda como escenario.

Sí hay **balanceo**, pero es automático y proporcional: al subir un peso, los demás conservan su valor, pero su
proporción baja porque la suma creció.

> **Ejemplo.** Si Macroeconomía pasa de 0.25 a 0.90, la suma de las dimensiones pasa de 1.00 a 1.65. Macroeconomía
> queda con 0.90 / 1.65 = **55 %** del índice (el panel lo dice debajo del deslizador) y Sistema bancario baja de 25 %
> a 0.25 / 1.65 = **15 %**, sin que nadie lo haya movido.

Con el peso de los países no hay balanceo: cada país se multiplica por la suya, sin mirar la de los demás.

# 5. Datos que faltan

Si un país no tiene dato en una variable, esa variable no cuenta para él: los promedios se hacen solo con los pesos
de lo que sí tiene. Así un dato faltante no lo hunde a 0.

El costo es que se le juzga con menos información. La columna **datos disponibles** (cobertura) dice qué parte del
peso total del modelo tiene dato en cada país:

```text
cobertura = Σ (peso real de las variables con dato) × 100
```

Hoy Puerto Rico compite con el **60 %** del modelo; Guatemala, Honduras y Venezuela con el 94.75 %.

Si todos los países tienen el mismo valor en una variable (o solo uno tiene dato), el min-max no se puede calcular
(divide por cero) y hoy esa variable queda como si faltara para todos. Es una decisión pendiente en
`RadarIndex.normalize`.

# 6. Límites del método

¿Es una buena forma de comparar países? Sí, para **filtrar y priorizar**. Es el método estándar de los índices compuestos (normalizar, ponderar y agregar,
como en el manual de la OCDE y el JRC de la Comisión Europea), y tiene tres ventajas claras: es transparente, se puede
revisar a mano y los supuestos (los pesos) quedan a la vista y se pueden discutir. No sirve para decir cuánto mejor es
un país que otro en términos absolutos, ni reemplaza el análisis de cada mercado.

Tiene límites que conviene conocer, ordenados de más a menos importantes con los datos de hoy:

1. **Los valores extremos aplastan la escala.** El min-max usa solo el mínimo y el máximo. Hoy el riesgo país EMBI va
   de 89 a 14 550 pb y la inflación de 0.7 % a 219 % (por Venezuela), así que casi todos los demás países sacan entre
   98 y 100 en esas variables y en la práctica no los diferencian. Algo parecido pasa con población (Brasil y México
   dejan a la mayoría cerca de 0). **Mejora posible:** recortar los extremos (por ejemplo, al percentil 5 y 95), usar
   logaritmo en las variables muy sesgadas (PIB per cápita, población, EMBI) o usar el puesto (percentil) en vez del
   valor.
2. **Todo es relativo al grupo.** Agregar o quitar un país, o un dato nuevo del mejor o del peor, mueve el puntaje de
   todos. Un 100 es «el mejor de estos 18», no «excelente».
3. **Es compensatorio.** El promedio deja que una dimensión muy buena tape otra muy mala: un país con macroeconomía
   excelente y sistema bancario débil puede quedar arriba. **Mejora posible:** una media geométrica (como el Índice
   de Desarrollo Humano), que castiga los desbalances, o un mínimo exigido por dimensión.
4. **El peso del país multiplica, no reparte.** Un país con total 90 y peso 0.5 empata con uno de 45 y peso 1.
   Funciona como filtro estratégico, pero mezcla «qué tan atractivo es» con «cuánto nos interesa». Si ese peso
   refleja criterios (cercanía, idioma, presencia de clientes), sería más claro medirlos como una dimensión más.
5. **Los datos faltantes favorecen a quien tiene menos datos** cuando lo que falta habría salido mal. **Mejora
   posible:** exigir una cobertura mínima (por ejemplo, 80 %) para entrar al ranking, o rellenar con la mediana.
6. **La dirección es una decisión de negocio.** Por ejemplo, hoy «Adultos con cuenta financiera» y «Activos de los 5
   mayores bancos» tienen `DIRECCION = -1`: se lee como oportunidad (menos bancarizado, menos concentrado), no como
   madurez. Vale la pena que el equipo lo confirme variable por variable.
7. **Los pesos son subjetivos.** No hay pesos correctos. Lo que da confianza es que el ranking no cambie mucho al
   moverlos: si los primeros puestos se mantienen con pesos razonables distintos (pestaña Comparar), la conclusión es
   sólida. Si cambian con un ajuste pequeño, los países están prácticamente empatados.

En la pestaña Por país, las fortalezas y debilidades ya se eligen y se dibujan por **puesto**, no por puntaje, para que
este efecto no las deforme: con el puntaje, México mostraba «Riesgo país 99» siendo 10.º de 17.

En resumen: el método es correcto y estándar para un ranking de priorización. El punto más urgente con los datos
actuales es el 1 (valores extremos). Los demás se manejan bien con criterio: mirar la cobertura, probar varios pesos
en Simulación y Comparar, y leer el índice como un orden, no como una medida absoluta.
