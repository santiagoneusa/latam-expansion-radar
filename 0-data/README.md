# 0-data

Los datos del proyecto. La aplicación lee los Excel de `scenarios/`; nunca lee `sources/`.

```text
0-data/
├── sources/<año>/   # descargas originales y su fuentes.xlsx
└── scenarios/       # todos los escenarios; la app abre siempre default.xlsx
```

- Hojas, columnas y reglas del Excel: [Estructura del Excel](../docs/Excel-Structure.md)
- Qué revisa la app en cada Excel: [Validaciones del Excel](../docs/Excel-Validations.md)
- Cómo se llena `sources/`: [Fuentes de datos](../docs/Data-Sources.md)
- De las fuentes a un escenario: [Guía de uso](../docs/User-Guide.md#4-flujo-de-trabajo-con-escenarios)
