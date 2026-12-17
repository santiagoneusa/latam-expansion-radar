# 0-data

Los datos del proyecto. La aplicación lee los Excel de `validated/` y `scenarios/`; nunca lee `sources/`.

```text
0-data/
├── sources/<año>/   # descargas originales y su fuentes.xlsx
├── scenarios/       # escenarios de trabajo
└── validated/       # escenarios aprobados; al abrir la app se usa el más reciente
```

- Hojas, columnas y reglas del Excel: [Estructura del Excel](../docs/Excel-Structure.md)
- Qué revisa la app en cada Excel: [Validaciones del Excel](../docs/Excel-Validations.md)
- Cómo se llena `sources/`: [Fuentes de datos](../docs/Data-Sources.md)
- De las fuentes a un escenario validado: [Guía de uso](../docs/User-Guide.md#4-flujo-de-trabajo-con-escenarios)
