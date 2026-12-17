# Tabla de contenido
1. [Definición](#1-definición)
2. [Estructura y nombres](#2-estructura-y-nombres)
3. [Python](#3-python)
4. [Interfaz](#4-interfaz)
5. [Revisión del código](#5-revisión-del-código)
6. [Documentación](#6-documentación)

# 1. Definición

Las reglas para mantener el proyecto pequeño y fácil de leer. Las versiones completas, para el asistente de código,
están en `.claude/rules/project-structure.md` y `.claude/rules/python.md`.

# 2. Estructura y nombres

- Menos carpetas y archivos es mejor: sin pruebas automáticas, sin scripts de datos de ejemplo y sin subpaquetes en
  `1-src`.
- El código, los nombres de archivo y los identificadores van en inglés; el Excel (hojas, columnas) y todo lo que lee
  una persona, en español.
- Una clase por archivo y el archivo se llama como la clase: `*Manager` y `*Validator` para archivos y datos, `*View`
  para pestañas, `*Util` para ayudas estáticas de la app.
- Hojas del Excel en minúscula (`paises`), columnas en MAYÚSCULA (`PAIS_ID`).
- Carpetas y archivos de datos en minúscula, sin tildes ni espacios; `FileManager.file_name` los sanea al guardar.
- Ningún nombre de marca o institución en el código, la interfaz, la documentación ni el Excel.

# 3. Python

- `from __future__ import annotations`, tipos en las firmas, comillas dobles, líneas de hasta 120 caracteres.
- Métodos estáticos y constantes con nombre.
- El docstring de una clase dice de qué se encarga y por qué; los comentarios son una línea corta que dice qué o por
  qué, nunca repiten el código.
- Rutas con `pathlib`, armadas desde `FileManager.DATA_ROOT`; nunca absolutas. Sin `print` ni `logging`.
- Los errores que el equipo puede corregir (un Excel, un nombre de archivo) se devuelven con un mensaje en español y
  la app los muestra.
- Las vistas son delgadas: llaman a las clases de `1-src` y dibujan; ninguna fórmula ni manejo de archivos dentro de
  una vista.
- Para validar un cambio se abre la app y se revisa un país a mano (por ejemplo, México: índice 67.71 con
  `scenarios/default.xlsx`).

# 4. Interfaz

- Una sola familia de azules: más pálido es menos atractivo, más profundo es más atractivo
  (`#f3f7fc` → `#7eaad8` → `#2f6db3` → `#0b3a75`). Los controles usan `#2f6db3`.
- Los cambios de puesto van en texto (▲▼), nunca en color.
- Una excepción a los azules son las barras con flecha de Por país (rojo → verde hacia el lado bueno), que
  siempre llevan las palabras «mejor» y «peor».
- La otra: la simulación sin guardar siempre se ve en amarillo (su opción en los selectores, el botón de la cabecera y la
  etiqueta de Simulación): avisa que esos pesos no están guardados en ningún Excel.
- Dos palabras, nunca otras: **escenario** es un Excel guardado y **simulación sin guardar** son los pesos movidos
  que aún no se guardan.
- Textos cortos y directos: una idea por frase, sin repetir lo que ya se ve (`A vs B`, no «Cómo cambia el ranking
  de A a B»).
- Cada bloque de contenido es una tarjeta con borde y título en negrilla.
- Lo que los widgets no hacen va en una plantilla Jinja2 de `2-app/templates`; las plantillas solo dibujan, los
  colores y números se calculan en Python.

# 5. Revisión del código

Antes de guardar un cambio:

```powershell
uv run ruff check .
```

```powershell
uv run ruff format --check .
```

Si una dependencia cambió, regenerar `requirements.txt` (ver [Entorno de desarrollo](Dev-Environment.md)).

# 6. Documentación

Un cambio en una ruta, una hoja, una columna o la fórmula actualiza en el mismo cambio la página que le corresponde:

| Si cambia… | Se actualiza |
|---|---|
| Hojas, columnas o reglas del Excel | [Estructura del Excel](Excel-Structure.md) y [Validaciones del Excel](Excel-Validations.md) |
| La fórmula o los pesos | [Método de cálculo](Calculation-Method.md) |
| Una pestaña | [Guía de uso](User-Guide.md) |
| Carpetas o clases | [Arquitectura de la aplicación](App-Architecture.md) |
| Dependencias o instalación | [Entorno de desarrollo](Dev-Environment.md) |
| Fuentes de un año | `0-data/sources/<año>/fuentes.xlsx` y [Fuentes de datos](Data-Sources.md) |
