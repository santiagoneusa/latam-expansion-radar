# Tabla de contenido
1. [Definición](#1-definición)
2. [Cabecera](#2-cabecera)
3. [Pestañas](#3-pestañas)
4. [Flujo de trabajo con escenarios](#4-flujo-de-trabajo-con-escenarios)

# 1. Definición

Cómo se usa la aplicación: qué muestra cada pestaña y cómo se pasa de unos datos nuevos a escenarios para comparar.
Para instalarla, ver [Entorno de desarrollo](Dev-Environment.md).

# 2. Cabecera

Arriba, centradas, están las pestañas. Debajo, en una fila, el título de la pestaña y:

| Control | Qué hace |
|---|---|
| **Escenario** | Lo que muestran Ranking, Por variable y Por país: un escenario guardado o, si hay una, la **simulación sin guardar**, que aparece de primera y en amarillo. Escoger otro escenario solo lo muestra: la simulación no se pierde. En Simulación este selector es el **escenario base**. Por defecto, `default`. |
| **Año** | El año de los datos. «Último disponible» toma, para cada país y variable, el dato más reciente. |
| **Simular** | Lleva a la pestaña Simulación. Mientras hay una simulación se pone amarillo y dice «Simulación sin guardar». |

En Comparar la cabecera no muestra escenario ni año: cada lado escoge los suyos. Si el archivo tiene datos
faltantes, un recuadro amarillo debajo de la cabecera dice cuáles (ver
[Validaciones del Excel](Excel-Validations.md)).

# 3. Pestañas

| Pestaña | Qué muestra |
|---|---|
| **Ranking** | Tres tarjetas (primer lugar, mayor cambio de puesto, países en el ranking), el mapa (más azul, más atractivo; los colores van del último al primero) y los 10 primeros con su cambio de puesto. El puntaje por dimensión queda en un desplegable. |
| **Por variable** | Una dimensión o una variable en todos los países, en el mapa (escala fija 0-100) y de mejor a peor. |
| **Por país** | Un país en todas sus variables y por dimensión. Sus fortalezas y debilidades se muestran como una barra con flecha (*linear gauge*): la flecha es el puesto del país entre los que tienen el dato, el extremo verde es el bueno, la marca blanca es la mediana y debajo van el mejor y el peor valor del grupo. |
| **Simulación** | Los pesos de cada dimensión, de sus variables y de cada país (todos de 0 a 1), con buscador. Al mover uno se forma la **simulación sin guardar**: las demás pestañas la muestran como una opción más del selector, al lado se ve cómo quedan los 10 primeros y se puede guardar como escenario nuevo. «Restablecer» vuelve a los pesos del escenario base. |
| **Comparar** | Dos escenarios lado a lado (o un escenario y la simulación sin guardar, en amarillo), cada uno con su año y con la misma escala de color, y la tabla «default vs Simulación sin guardar». Los mapas y las columnas llevan el nombre de cada escenario. |
| **Configuración** | Cargar un Excel como escenario nuevo (se revisa antes de guardarlo) y escoger el escenario base. |

Los mapas usan Leaflet, que se carga desde internet: sin conexión, el resto de la app funciona pero los mapas quedan
en blanco.

# 4. Flujo de trabajo con escenarios

```mermaid
flowchart LR
    A[Descargar fuentes<br>0-data/sources/año] --> B[Armar el Excel<br>a mano]
    B --> C[Configuración:<br>Cargar Excel]
    C -->|con errores| B
    C --> D[Simulación:<br>mover pesos]
    D --> E[Guardar como<br>escenario nuevo]
    E --> F[Comparar]
    F --> D
```

1. Se descargan los archivos oficiales a `0-data/sources/<año>/`, sin cambios, y se anota cada descarga en el
   `fuentes.xlsx` de ese año (ver [Fuentes de datos](Data-Sources.md)).
2. A mano, se pasan los valores a un Excel con las cuatro hojas de entrada (ver
   [Estructura del Excel](Excel-Structure.md)).
3. En **Configuración → Cargar Excel** se guarda como escenario nuevo; para que sea el de partida, se reemplaza `default.xlsx` en la carpeta. Si tiene
   errores, se listan y no se guarda.
4. En **Simulación** se mueven los pesos sobre el escenario base. **Guardar como escenario** crea un Excel nuevo con
   esos pesos; el escenario base queda intacto.
5. En **Comparar** se revisa la simulación o el escenario nuevo frente a `default`, y se sigue afinando.
6. Cuando un escenario queda bien, su nombre lo dice (por ejemplo `banca_2026_final`). Reemplazar o borrar escenarios
   se hace directamente en `0-data/scenarios/`.

Los archivos también se pueden abrir directamente con Excel desde su carpeta. Si se edita el archivo seleccionado
mientras la app está abierta, la app lo vuelve a leer y revisar en el siguiente clic.
