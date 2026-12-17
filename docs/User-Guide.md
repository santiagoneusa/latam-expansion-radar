# Tabla de contenido
1. [Definición](#1-definición)
2. [Cabecera](#2-cabecera)
3. [Pestañas](#3-pestañas)
4. [Flujo de trabajo con escenarios](#4-flujo-de-trabajo-con-escenarios)

# 1. Definición

Cómo se usa la aplicación: qué muestra cada pestaña y cómo se pasa de unos datos nuevos a un escenario validado.
Para instalarla, ver [Entorno de desarrollo](Dev-Environment.md).

# 2. Cabecera

Arriba, centradas, están las pestañas. Debajo, en una fila, el título de la pestaña y:

| Control | Qué hace |
|---|---|
| **Archivo** | El Excel que se usa (validados y escenarios). Por defecto, el validado más reciente. |
| **Año** | El año de los datos. «Último disponible» toma, para cada país y variable, el dato más reciente. |
| **Ajustar pesos** | Lleva a la pestaña Simulación. Mientras haya pesos cambiados sin guardar dice «Escenario temporal sin guardar». |

En Comparar la cabecera no muestra archivo ni año: cada escenario escoge los suyos. Si el archivo tiene datos
faltantes, un recuadro amarillo debajo de la cabecera dice cuáles (ver
[Validaciones del Excel](Excel-Validations.md)).

# 3. Pestañas

| Pestaña | Qué muestra |
|---|---|
| **Ranking** | Tres tarjetas (primer lugar, mayor cambio de puesto, países en el ranking), el mapa (más azul, más atractivo; los colores van del último al primero) y los 10 primeros con su cambio de puesto. El puntaje por dimensión queda en un desplegable. |
| **Por variable** | Una dimensión o una variable en todos los países, en el mapa (escala fija 0-100) y de mejor a peor. |
| **Por país** | Un país en todas sus variables y por dimensión. Sus fortalezas y debilidades se muestran como una barra con flecha (*linear gauge*): la flecha es el puesto del país entre los que tienen el dato, el extremo verde es el bueno, la marca blanca es la mediana y debajo van el mejor y el peor valor del grupo. |
| **Simulación** | Los pesos de cada dimensión, de sus variables y de cada país (todos de 0 a 1), con buscador. Al mover uno se forma un **escenario temporal**: todas las pestañas se recalculan con él, al lado se ve cómo quedan los 10 primeros y se puede guardar como Excel nuevo. «Restablecer» vuelve a los pesos del archivo. |
| **Comparar** | Dos escenarios lado a lado, cada uno con su archivo (o el escenario temporal, si hay cambios) y su año, con la misma escala de color, y una tabla de cómo cambia el ranking de A a B. |
| **Configuración** | Cargar un Excel como escenario o como validado (se revisa antes de guardarlo), seleccionar cualquier archivo y validar un escenario. |

Los mapas usan Leaflet, que se carga desde internet: sin conexión, el resto de la app funciona pero los mapas quedan
en blanco.

# 4. Flujo de trabajo con escenarios

```mermaid
flowchart LR
    A[Descargar fuentes<br>0-data/sources/año] --> B[Armar el Excel<br>a mano]
    B --> C[Configuración:<br>Cargar archivo]
    C -->|con errores| B
    C --> D[Simulación:<br>mover pesos]
    D --> E[Guardar como<br>escenario]
    E --> F[Comparar]
    F --> G[Configuración:<br>Validar]
```

1. Se descargan los archivos oficiales a `0-data/sources/<año>/`, sin cambios, y se anota cada descarga en el
   `fuentes.xlsx` de ese año (ver [Fuentes de datos](Data-Sources.md)).
2. A mano, se pasan los valores a un Excel con las cuatro hojas de entrada (ver
   [Estructura del Excel](Excel-Structure.md)).
3. En **Configuración → Cargar archivo** se escoge si se guarda como escenario o como validado. Si tiene errores, se
   listan y no se guarda.
4. En **Simulación** se mueven los pesos; **Guardar como escenario** crea un Excel nuevo en `0-data/scenarios/` con
   esos pesos. El archivo seleccionado no cambia.
5. En **Comparar** se revisa si el ranking se mantiene con pesos distintos.
6. En **Configuración**, **Validar** copia un escenario a `0-data/validated/`; el escenario se conserva.

Los archivos también se pueden abrir directamente con Excel desde su carpeta. Si se edita el archivo seleccionado
mientras la app está abierta, la app lo vuelve a leer y revisar en el siguiente clic.
