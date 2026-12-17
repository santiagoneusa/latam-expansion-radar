# Tabla de contenido
1. [Definición](#1-definición)
2. [Estructura del archivo GeoJSON](#2-estructura-del-archivo-geojson)
3. [Cómo lo usa el mapa](#3-cómo-lo-usa-el-mapa)

# 1. Definición

El GeoJSON guarda las fronteras de los países que dibujan los mapas. Está en `2-app/static/latam.geojson` y la app lo
sirve en `/app/static/latam.geojson`. A diferencia del Excel, el equipo no lo edita: viene de
[Natural Earth](https://www.naturalearthdata.com/) (dominio público), recortado a América.

# 2. Estructura del archivo GeoJSON

Es un `FeatureCollection` con un `Feature` por país (29 en total). Cada uno tiene una geometría `MultiPolygon` y tres
propiedades:

| Propiedad | Qué es | Ejemplo |
|---|---|---|
| `id` | Código ISO de 3 letras; se cruza con `PAIS_ID` del Excel | `ARG` |
| `name` | Nombre en español | `Argentina` |
| `label` | `[latitud, longitud]` donde va la etiqueta del país | `[-35.22, -65.15]` |

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": { "id": "ARG", "name": "Argentina", "label": [-35.22, -65.15] },
      "geometry": { "type": "MultiPolygon", "coordinates": [[[[-68.6, -52.3], "..."]]] }
    }
  ]
}
```

# 3. Cómo lo usa el mapa

- `MapUtil` arma, en Python, el color y el texto de cada `PAIS_ID` del resultado; la plantilla `map.html` los pinta
  sobre las fronteras con Leaflet.
- Los países del GeoJSON que no están en el Excel (Estados Unidos, Cuba, Guyana…) se dibujan en gris muy claro, como contexto.
- El mapa se encuadra en los países que están en el Excel.
- Un país del Excel que no esté en el GeoJSON sale en el ranking y en las tablas, pero no en el mapa. Para agregarlo
  hay que incluir su frontera con un `id` igual a su `PAIS_ID`.

Para revisar el archivo después de un cambio se puede abrir en un validador como
[geojsonlint.com](https://geojsonlint.com).
