# Radar Inmobiliario

Aplicación web interactiva para explorar publicaciones históricas de propiedades en Argentina. Permite comparar precios, superficies y ubicaciones mediante filtros, indicadores y visualizaciones.

## Tecnologías

- **Python**: lógica y procesamiento.
- **Streamlit**: interfaz web.
- **Pandas y NumPy**: preparación y análisis de datos.
- **Plotly**: visualizaciones interactivas.
- **Pytest**: pruebas automatizadas.

## Funcionalidades

- Filtros por tipo de propiedad, zona, presupuesto, superficie, dormitorios y localidad.
- Indicadores de precio mediano, superficie mediana y precio mediano por metro cuadrado.
- Gráfico de relación entre precio y superficie.
- Comparación de precios por tipo de inmueble y zona.
- Tabla de resultados y descarga en CSV.
- Sección de metodología y limitaciones de los datos.
- Carga automática de la fuente de datos y alternativa para subir un archivo CSV o ZIP.

## Fuente y alcance de los datos

La aplicación utiliza publicaciones históricas del conjunto de datos Properati. Los registros permiten realizar comparaciones descriptivas, pero no confirman que una propiedad continúe disponible ni constituyen una tasación profesional.

Se requieren las columnas de tipo de propiedad, zona, localidad, precio, superficie, ambientes, dormitorios, baños y coordenadas. Si la fuente automática no está disponible, se puede cargar un CSV o ZIP que contenga el conjunto de datos.

## Ejecutar localmente

Se recomienda Python 3.11 o superior.

```bash
python -m venv .venv
```

En Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

En Linux o macOS:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```

La aplicación estará disponible normalmente en http://localhost:8501.

## Pruebas

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Despliegue

1. Conecta este repositorio en Streamlit Community Cloud.
2. Selecciona la rama `main`.
3. Define `app.py` como archivo principal.
4. Despliega la aplicación.

Las dependencias están declaradas en `requirements.txt`. No se necesita una clave de API para ejecutar el análisis.

## Estructura

```text
.
├── app.py
├── data_loader.py
├── data_processing.py
├── requirements.txt
├── requirements-dev.txt
├── .streamlit/
│   └── config.toml
├── docs/
│   └── METHODOLOGY.md
├── tests/
│   ├── test_processing.py
│   ├── test_data_loader.py
│   └── test_app_smoke.py
└── .github/
    └── workflows/
        └── ci.yml
```
