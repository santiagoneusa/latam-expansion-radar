# Latam Expansion Radar

Simulador para decidir a qué países de Latinoamérica conviene expandirse. Combina variables públicas de
macroeconomía, microeconomía, libertad económica, mercado de capitales y sistema bancario en un índice por país; deja
mover los pesos, guardar escenarios, compararlos y marcar los aprobados como validados.

## Estructura

```text
latam-expansion-radar/
├── 0-data/              # fuentes por año, escenarios y validados (ver 0-data/README.md)
├── 1-src/               # la lógica, una clase por archivo
│   ├── FileManager.py        rutas, listar, guardar y validar archivos
│   ├── ExcelDataManager.py   leer y escribir el Excel
│   ├── ExcelValidator.py     revisar un Excel antes de usarlo
│   ├── RadarIndex.py         la fórmula del índice
│   └── ScenarioManager.py    aplicar pesos y armar el Excel de un escenario
├── 2-app/               # la aplicación web (Streamlit + plantillas HTML)
│   ├── app.py                pestañas, cabecera (archivo, año, escenario temporal) y navegación
│   ├── components/           panel de pesos, tarjetas, mapas Leaflet y gráficas
│   ├── templates/            plantillas Jinja2: mapa, tarjetas y ranking
│   ├── static/               estilos (app.css) y fronteras de los países (latam.geojson)
│   └── views/                Ranking · Por variable · Por país · Simulación · Comparar · Configuración
├── METHODOLOGY.md        # cómo se calcula el índice y qué tan confiable es
├── pyproject.toml        # dependencias que usa el proyecto (se editan aquí)
├── uv.lock               # versiones exactas para uv
└── requirements.txt      # las mismas versiones exactas para pip
```

## Instalar y abrir (desde cero)

Se instala una sola vez por computador. Los comandos son para PowerShell en Windows; en Mac o Linux se usa la terminal
con el comando equivalente que aparece al lado.

### 1. Tener la carpeta del proyecto

Se copia la carpeta `latam-expansion-radar` al computador (o se clona con `git clone <url del repositorio>`) y se abre
una terminal dentro de ella:

```powershell
cd C:\ruta\donde\quedo\latam-expansion-radar
```

### 2. Crear el ambiente virtual e instalar las dependencias

El ambiente virtual es una carpeta `.venv` con su propio Python y las librerías del proyecto, separada del resto del
computador. Se crea con **una** de estas dos opciones:

| | Opción A: uv (recomendada) | Opción B: pip |
|---|---|---|
| Qué se necesita | Solo uv; si falta Python, uv lo descarga | Python 3.12 o superior ya instalado |
| De dónde salen las versiones | `pyproject.toml` + `uv.lock` | `requirements.txt` (las mismas versiones exactas) |
| Hay que activar el ambiente | No: `uv run` lo usa solo | Sí, cada vez que se abre una terminal |

#### Opción A: uv

Instalar uv (una sola vez):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

En Mac o Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`. Después se cierra y se abre de nuevo la terminal, y
se comprueba con `uv --version`.

Crear el ambiente e instalar todo:

```powershell
uv sync
```

Crea `.venv` e instala las versiones exactas de `uv.lock` (incluye ruff, para revisar el código). La primera vez
tarda uno o dos minutos.

#### Opción B: pip

Comprobar que Python es 3.12 o superior (si no está, se instala desde [python.org](https://www.python.org/downloads/)
marcando «Add python.exe to PATH»):

```powershell
python --version
```

Crear el ambiente:

```powershell
python -m venv .venv
```

Activarlo (cada vez que se abre una terminal nueva; el prompt empieza a mostrar `(.venv)`):

```powershell
.venv\Scripts\Activate.ps1
```

En Mac o Linux: `source .venv/bin/activate`. Instalar las dependencias:

```powershell
pip install -r requirements.txt
```

### 3. Abrir la aplicación

Siempre desde la carpeta del proyecto, para que se aplique el tema de `.streamlit/config.toml`:

| Opción A: uv | Opción B: pip (con el ambiente activado) |
|---|---|
| `uv run streamlit run 2-app/app.py` | `streamlit run 2-app/app.py` |

Se abre el navegador en `http://localhost:8501`. Para cerrarla, `Ctrl + C` en la terminal. Las siguientes veces basta
con abrir una terminal en la carpeta (y, con pip, activar el ambiente) y repetir este paso.

### Actualizar cuando llega una versión nueva

Con uv: `uv sync`. Con pip, con el ambiente activado: `pip install -r requirements.txt`.

### Las dependencias

- `pyproject.toml` declara las librerías que usa el proyecto (Streamlit, pandas, Plotly, openpyxl, Jinja2 y, para
  revisar el código, ruff). Es el único lugar donde se agregan o quitan.
- `uv.lock` fija la versión exacta de cada una y de las que ellas necesitan; lo escribe uv.
- `requirements.txt` es la misma lista de versiones exactas para pip. No se edita a mano: después de cambiar una
  dependencia (`uv add <librería>` o `uv remove <librería>`) se regenera con el comando que aparece en su primera
  línea:

```powershell
uv export --format requirements-txt --no-hashes --no-dev --no-annotate -o requirements.txt
```

### Problemas frecuentes

| Qué pasa | Qué hacer |
|---|---|
| `uv` no se reconoce como comando | Cerrar y abrir de nuevo la terminal después de instalarlo |
| `python` no se reconoce o abre la Microsoft Store | Instalar Python desde python.org marcando «Add python.exe to PATH» |
| PowerShell no deja ejecutar `Activate.ps1` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y volver a activar |
| `streamlit` no se reconoce (opción pip) | El ambiente no está activado: correr `.venv\Scripts\Activate.ps1` |
| El puerto 8501 está ocupado | Agregar `--server.port 8502` al comando de abrir |
| La app se ve sin colores ni tipografía propios | Se abrió desde otra carpeta: volver a la carpeta del proyecto |
| Los mapas salen en blanco | Leaflet se carga desde internet: revisar la conexión |
| Un Excel aparece con errores | Ver el mensaje en la app y el contrato en `0-data/README.md` |

## Usar la aplicación

- **Arriba:** las pestañas (Ranking, Por variable, Por país, Simulación, Comparar, Configuración), el archivo
  seleccionado (validados y escenarios), el año y un botón que lleva a Simulación. Mientras haya pesos cambiados sin
  guardar, ese botón dice «Escenario temporal sin guardar».
- **Ranking:** primer lugar, mayor cambio de puesto y países en el ranking; el mapa (más azul, más atractivo; los
  colores van del último al primero) y los 10 primeros con su cambio de puesto. El puntaje por dimensión queda en un
  desplegable debajo.
- **Por variable:** una dimensión o una variable en todos los países, en el mapa y de mejor a peor.
- **Por país:** un país en todas las variables, por dimensión, con fortalezas y debilidades.
- **Simulación:** el peso de cada dimensión y de sus variables y, al final, el peso de cada país (todos de 0 a 1). Al mover uno
  se forma un **escenario temporal**: todas las pestañas se recalculan con él, al lado se ve cómo quedan los 10
  primeros y se puede guardar como un Excel nuevo en Escenarios. «Restablecer» vuelve a los pesos del archivo.
- **Comparar:** dos escenarios lado a lado, cada uno con su archivo (o, si hay cambios, el escenario temporal) y su
  año, con la misma escala de color, y cómo cambia el ranking. Aquí la cabecera no muestra archivo ni año.
- **Configuración:** cargar un Excel como escenario o como validado (se revisa antes de guardarlo), seleccionar
  cualquier archivo (el que está en uso aparece en verde, «Seleccionado») y validar un escenario.

Los mapas usan Leaflet, que se carga desde internet (unpkg.com): sin conexión, el resto de la app funciona pero los
mapas quedan en blanco. Las fronteras son de Natural Earth (dominio público), recortadas a América en
`2-app/static/latam.geojson`.

## Revisión del código

Con uv (ruff ya viene en `uv sync`):

```powershell
uv run ruff check .
```

```powershell
uv run ruff format --check .
```

Con pip, ruff se instala aparte en el ambiente activado (`pip install ruff`) y se corre sin `uv run`:
`ruff check .` y `ruff format --check .`.
