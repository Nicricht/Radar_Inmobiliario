# Datos y metodología

## Alcance

Radar Inmobiliario explora publicaciones históricas de propiedades en Argentina. Para que las comparaciones de precios sean consistentes, el análisis conserva únicamente registros de operaciones de venta expresados en dólares estadounidenses (USD).

Los datos no confirman la disponibilidad actual de una propiedad y no constituyen una tasación profesional.

## Variables utilizadas

- **Ubicación:** zona, localidad, latitud y longitud.
- **Características:** tipo de propiedad, ambientes, dormitorios y baños.
- **Dimensiones:** superficie total y superficie cubierta.
- **Precio:** valor publicado en USD.

## Preparación

1. Se validan las columnas necesarias y se convierten las variables numéricas.
2. Se filtran operaciones de venta en USD.
3. Los valores faltantes de baños y superficies se imputan con la mediana del tipo de propiedad.
4. Las coordenadas faltantes se imputan con la mediana de la localidad.
5. Se identifican valores extremos con IQR y Z-score. Se excluyen únicamente los registros identificados por ambos métodos.
6. Se descartan registros con precios o superficies no positivos.
7. Se calcula el precio por metro cuadrado dividiendo el precio por la superficie total.

## Indicadores

- **Precio mediano:** valor central de los precios publicados en el conjunto filtrado.
- **Superficie mediana:** valor central de las superficies totales.
- **Precio mediano por m²:** mediana de los cocientes individuales entre precio y superficie total.

La mediana reduce la influencia de valores extremos, aunque no elimina las diferencias entre inmuebles por antigüedad, estado, ubicación exacta, calidad constructiva u otras características.

## Limitaciones

- El conjunto de datos es histórico y puede no reflejar la oferta vigente.
- Los precios publicados no necesariamente coinciden con los precios finales de transacción.
- El precio por metro cuadrado es un indicador descriptivo, no una tasación.
- Los resultados dependen de la cobertura y calidad de la fuente de datos.
