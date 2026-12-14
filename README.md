# Radar Inmobiliario

Radar Inmobiliario es una aplicación interactiva para explorar publicaciones históricas de propiedades en Argentina. Permite comparar precios publicados, superficies, tipos de inmuebles y ubicaciones.

## ¿Para qué sirve?

Puedes utilizarla para:

- Consultar referencias históricas de precios de propiedades.
- Comparar publicaciones por tipo de inmueble y zona.
- Explorar el precio mediano por metro cuadrado.
- Filtrar por presupuesto, superficie, dormitorios y localidad.
- Descargar los resultados de una búsqueda en CSV.

**Importante:** los datos son históricos. La aplicación no ofrece propiedades para comprar, no permite reservar y no confirma disponibilidad actual. Sus resultados son descriptivos y no constituyen una tasación profesional.

## Cómo utilizarla

1. Abre la aplicación.
2. En el panel izquierdo, selecciona el tipo de propiedad o la zona que te interesa.
3. Si lo necesitas, indica presupuesto, superficie mínima, dormitorios o localidad.
4. Revisa el precio mediano, el precio por metro cuadrado y los gráficos.
5. Abre «Ver publicaciones» para revisar los registros y descargar los resultados.

No es necesario completar todos los filtros. Las opciones «Todos», «Todas» y «Cualquiera» permiten comenzar con el conjunto completo.

## Fuente de datos

La aplicación utiliza un conjunto público de publicaciones de propiedades en Argentina. Para cargarlo automáticamente se utiliza la fuente pública de Kaggle:

https://www.kaggle.com/datasets/msorondo/argentina-venta-de-propiedades

Si la descarga automática no está disponible, puedes cargar un archivo CSV o ZIP compatible desde la propia aplicación.

El análisis conserva operaciones de venta expresadas en dólares estadounidenses (USD), valida las columnas necesarias y realiza la preparación de los datos antes de mostrar los resultados.

## Tecnologías

- Python
- Streamlit
- Pandas y NumPy
- Plotly
- Pytest

## Ejecutar localmente

Se recomienda Python 3.11 o superior.

\`\`\`bash
python -m venv .venv
\`\`\`

En Windows PowerShell:

\`\`\`powershell
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
\`\`\`

En Linux o macOS:

\`\`\`bash
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
\`\`\`

La aplicación estará disponible normalmente en http://localhost:8501.

## Pruebas

\`\`\`bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
\`\`\`

## Despliegue

1. Conecta este repositorio en Streamlit Community Cloud.
2. Selecciona la rama \`main\`.
3. Define \`app.py\` como archivo principal.
4. Despliega la aplicación.

## Estructura

\`\`\`text
.
├── app.py
├── data_loader.py
├── data_processing.py
├── requirements.txt
├── requirements-dev.txt
├── .streamlit/
│   └── config.toml
├── docs/
│   ├── METHODOLOGY.md
│   ├── USER_GUIDE.md
│   └── PUBLIC_CONTENT_POLICY.md
├── scripts/
│   └── check_public_content.py
├── tests/
└── .github/
    └── workflows/
        └── ci.yml
\`\`\`
