# Tabla de contenido
1. [Definición](#1-definición)
2. [Requisitos](#2-requisitos)
3. [Ambiente virtual e instalación](#3-ambiente-virtual-e-instalación)
4. [Abrir la aplicación](#4-abrir-la-aplicación)
5. [Actualizar y manejar dependencias](#5-actualizar-y-manejar-dependencias)
6. [Problemas frecuentes](#6-problemas-frecuentes)

# 1. Definición

Esta guía instala el proyecto desde cero en un computador y lo abre. Se hace una sola vez por computador. La
aplicación es [_Streamlit_](https://streamlit.io/) (Python); no tiene base de datos ni servidor aparte.

```text
latam-expansion-radar/
├── 0-data/             # escenarios (Excel) y fuentes por año
├── 1-src/              # la lógica (Python)
├── 2-app/              # la aplicación web (Streamlit)
├── docs/               # esta documentación
├── .streamlit/         # tema y configuración de Streamlit
├── pyproject.toml      # dependencias que usa el proyecto (se editan aquí)
├── uv.lock             # versiones exactas para uv
└── requirements.txt    # las mismas versiones exactas para pip
```

Los comandos son para PowerShell en Windows; en Mac o Linux se usa la terminal con el comando equivalente que aparece
al lado.

# 2. Requisitos

- [Git](https://git-scm.com/downloads), para clonar el repositorio (o una copia de la carpeta).
- **Una** de estas dos herramientas:
  - [uv](https://docs.astral.sh/uv/) (recomendada): si falta Python, uv lo descarga.
  - [Python](https://www.python.org/downloads/) 3.12 o superior, con pip.
- Internet la primera vez (para instalar) y para ver los mapas (Leaflet se carga desde unpkg.com).

Clonar el repositorio y entrar a la carpeta:

```powershell
git clone https://github.com/santiagoneusa/latam-expansion-radar.git
```

```powershell
cd latam-expansion-radar
```

# 3. Ambiente virtual e instalación

El ambiente virtual es una carpeta `.venv` con su propio Python y las librerías del proyecto, separada del resto del
computador. Se crea con **una** de estas dos opciones:

| | Opción A: uv (recomendada) | Opción B: pip |
|---|---|---|
| Qué se necesita | Solo uv | Python 3.12 o superior ya instalado |
| De dónde salen las versiones | `pyproject.toml` + `uv.lock` | `requirements.txt` (las mismas versiones exactas) |
| Hay que activar el ambiente | No: `uv run` lo usa solo | Sí, cada vez que se abre una terminal |

## 3.1 Opción A: uv

Instalar uv (una sola vez):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

En Mac o Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`. Después se cierra y se abre de nuevo la terminal y
se comprueba con `uv --version`.

Crear el ambiente e instalar todo (incluye black y flake8, para formatear y revisar el código; la primera vez tarda uno o dos minutos):

```powershell
uv sync
```

## 3.2 Opción B: pip

Comprobar la versión de Python (si no está, se instala desde python.org marcando «Add python.exe to PATH»):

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

# 4. Abrir la aplicación

Siempre desde la carpeta del proyecto, para que se aplique el tema de `.streamlit/config.toml`:

| Opción A: uv | Opción B: pip (con el ambiente activado) |
|---|---|
| `uv run streamlit run 2-app/app.py` | `streamlit run 2-app/app.py` |

Se abre el navegador en `http://localhost:8501`. Para cerrarla, `Ctrl + C` en la terminal. Las siguientes veces basta
con abrir una terminal en la carpeta (y, con pip, activar el ambiente) y repetir este paso.

# 5. Actualizar y manejar dependencias

Cuando llega una versión nueva del proyecto: con uv, `uv sync`; con pip y el ambiente activado,
`pip install -r requirements.txt`.

| Archivo | Para qué | Quién lo edita |
|---|---|---|
| `pyproject.toml` | Las librerías que usa el proyecto (Streamlit, pandas, Plotly, openpyxl, Jinja2; y black y flake8 para el código) | Se edita con `uv add <librería>` o `uv remove <librería>` |
| `uv.lock` | La versión exacta de cada librería y de las que ellas necesitan | Lo escribe uv |
| `requirements.txt` | Las mismas versiones exactas, para pip | Se regenera, nunca a mano |

Después de cambiar una dependencia se regenera `requirements.txt`:

```powershell
uv export --format requirements-txt --no-hashes --no-dev --no-annotate -o requirements.txt
```

# 6. Problemas frecuentes

| Qué pasa | Qué hacer |
|---|---|
| `uv` no se reconoce como comando | Cerrar y abrir de nuevo la terminal después de instalarlo |
| `python` no se reconoce o abre la Microsoft Store | Instalar Python desde python.org marcando «Add python.exe to PATH» |
| PowerShell no deja ejecutar `Activate.ps1` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` y volver a activar |
| `streamlit` no se reconoce (opción pip) | El ambiente no está activado: correr `.venv\Scripts\Activate.ps1` |
| El puerto 8501 está ocupado | Agregar `--server.port 8502` al comando de abrir |
| La app se ve sin colores ni tipografía propios | Se abrió desde otra carpeta: volver a la carpeta del proyecto |
| Los mapas salen en blanco | Leaflet se carga desde internet: revisar la conexión |
| No se puede renombrar o borrar una carpeta del proyecto | La app está abierta y la usa: cerrarla con `Ctrl + C` |
| Un Excel aparece con errores | Leer el mensaje en la app y la página [Validaciones del Excel](Excel-Validations.md) |
