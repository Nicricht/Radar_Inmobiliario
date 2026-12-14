from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from data_loader import load_properati, load_uploaded_properties
from data_processing import filter_properties

st.set_page_config(
    page_title="Radar Inmobiliario",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      :root { --radar-red: #B30000; --radar-gold: #D6A400; --radar-ink: #171717; }
      .block-container { padding-top: 1.8rem; padding-bottom: 2.2rem; }
      .radar-eyebrow { color: var(--radar-red); font-weight: 800; letter-spacing: .12em;
                       text-transform: uppercase; font-size: .75rem; }
      .radar-note { border-left: 4px solid var(--radar-gold); padding: .75rem 1rem;
                    background: #FFF9E6; border-radius: 0 .5rem .5rem 0; color: #292929; }
      [data-testid="stMetric"] { background: #FFFDF7; border: 1px solid #E8DDB8;
                                  padding: .85rem 1rem; border-radius: .7rem; }
      [data-testid="stMetricLabel"] { color: #454545; }
      h1, h2, h3 { color: var(--radar-ink); }
      footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner="Cargando los datos inmobiliarios...")
def get_default_dataset():
    return load_properati(Path(__file__).resolve().parent)


@st.cache_data(show_spinner="Leyendo el archivo seleccionado...")
def get_uploaded_dataset(file_name: str, file_content: bytes):
    return load_uploaded_properties(file_name, file_content)


def reset_filters():
    st.session_state["property_type_filter"] = "Todos"
    st.session_state["zone_filter"] = "Todas"
    st.session_state["budget_filter"] = 0
    st.session_state["surface_filter"] = 0
    st.session_state["bedrooms_filter"] = "Cualquiera"
    st.session_state["locality_filter"] = ""


st.markdown(
    '<div class="radar-eyebrow">Explorador de precios de propiedades</div>',
    unsafe_allow_html=True,
)
st.title("Radar Inmobiliario")
st.markdown(
    "Compara publicaciones históricas de propiedades en Argentina y explora "
    "cómo cambian los precios según el inmueble, la superficie y la ubicación."
)
st.markdown(
    '<div class="radar-note"><b>Antes de empezar:</b> esta herramienta analiza '
    'publicaciones históricas. No ofrece propiedades para comprar, no permite reservar '
    'y no confirma disponibilidad actual. Sus valores son referencias descriptivas, '
    'no tasaciones profesionales.</div>',
    unsafe_allow_html=True,
)

st.markdown("### ¿Qué puedes averiguar?")
purpose1, purpose2, purpose3 = st.columns(3)
with purpose1:
    with st.container(border=True):
        st.markdown("**1. Explorar precios**")
        st.write("Consulta cuánto se publicaban propiedades según su tipo y características.")
with purpose2:
    with st.container(border=True):
        st.markdown("**2. Comparar ubicaciones**")
        st.write("Observa cómo varían los precios entre zonas y localidades.")
with purpose3:
    with st.container(border=True):
        st.markdown("**3. Comparar por superficie**")
        st.write("Revisa el precio total y el valor mediano por metro cuadrado.")

st.markdown("### ¿Cómo se utiliza?")
step1, step2, step3 = st.columns(3)
with step1:
    st.markdown("**Paso 1. Elige**")
    st.write("En el panel izquierdo, selecciona el tipo de inmueble o la zona que te interesa.")
with step2:
    st.markdown("**Paso 2. Ajusta**")
    st.write("Si quieres, agrega un presupuesto, superficie mínima, dormitorios o localidad.")
with step3:
    st.markdown("**Paso 3. Compara**")
    st.write("Revisa los indicadores, gráficos y publicaciones que coinciden con tu búsqueda.")

st.info(
    "No necesitas completar todos los filtros. Si los dejas en «Todos» o "
    "«Cualquiera», podrás comenzar viendo el conjunto completo de datos."
)

try:
    df, _, _ = get_default_dataset()
    data_source_label = "Conjunto de datos público"
except Exception:
    st.warning(
        "No se pudo cargar automáticamente la fuente de datos. "
        "Puedes descargar un archivo CSV o ZIP compatible y cargarlo aquí."
    )
    st.markdown(
        "[Consultar el conjunto de datos público](https://www.kaggle.com/datasets/msorondo/argentina-venta-de-propiedades)"
    )
    uploaded_file = st.file_uploader(
        "Selecciona el archivo de propiedades",
        type=["csv", "zip"],
        help="El archivo debe contener los campos de precio, moneda, operación, tipo de inmueble y ubicación.",
    )
    if uploaded_file is None:
        st.stop()
    try:
        df, _, _ = get_uploaded_dataset(
            uploaded_file.name,
            uploaded_file.getvalue(),
        )
        data_source_label = "Archivo cargado"
    except Exception:
        st.error(
            "No pudimos leer ese archivo. Comprueba que sea un CSV o ZIP válido "
            "con los campos necesarios de propiedades."
        )
        st.stop()

if df.empty:
    st.error("No hay publicaciones válidas para mostrar en este conjunto de datos.")
    st.stop()

available_types = sorted(
    value for value in df["property_type"].dropna().unique().tolist() if value
)
available_zones = sorted(
    value for value in df["l2"].dropna().unique().tolist() if value
)

example_col, example_hint = st.columns([1, 2])
with example_col:
    if st.button("Probar ejemplo: departamentos en Capital Federal", use_container_width=True):
        st.session_state["property_type_filter"] = (
            "Departamento" if "Departamento" in available_types else "Todos"
        )
        st.session_state["zone_filter"] = (
            "Capital Federal" if "Capital Federal" in available_zones else "Todas"
        )
        st.rerun()
with example_hint:
    st.caption(
        "¿No sabes por dónde empezar? Prueba una búsqueda de ejemplo y luego cambia los filtros."
    )

with st.sidebar:
    st.header("Tu búsqueda")
    st.caption(
        "Empieza por el tipo de inmueble o la zona. Los demás filtros son opcionales."
    )

    type_options = ["Todos"] + available_types
    st.selectbox(
        "¿Qué tipo de propiedad?",
        options=type_options,
        index=0,
        key="property_type_filter",
        help="Por ejemplo: departamento, casa o PH. «Todos» incluye cualquier tipo disponible.",
    )

    zone_options = ["Todas"] + available_zones
    st.selectbox(
        "¿En qué zona?",
        options=zone_options,
        index=0,
        key="zone_filter",
        help="Selecciona una zona para limitar los resultados.",
    )

    st.number_input(
        "Presupuesto máximo (USD)",
        min_value=0,
        max_value=1000000000,
        value=0,
        step=5000,
        key="budget_filter",
        help="Escribe 0 si no quieres aplicar un límite de presupuesto.",
    )

    st.number_input(
        "Superficie mínima (m²)",
        min_value=0,
        max_value=100000,
        value=0,
        step=5,
        key="surface_filter",
        help="Escribe 0 para incluir cualquier superficie.",
    )

    st.selectbox(
        "Dormitorios mínimos",
        options=["Cualquiera", "1", "2", "3", "4", "5 o más"],
        index=0,
        key="bedrooms_filter",
        help="«Cualquiera» no limita la cantidad de dormitorios.",
    )

    st.text_input(
        "Localidad o barrio",
        placeholder="Ej.: Palermo",
        key="locality_filter",
        help="Escribe una parte del nombre de la localidad. Déjalo vacío para incluir todas.",
    )

    st.divider()
    st.button(
        "Restablecer búsqueda",
        use_container_width=True,
        on_click=reset_filters,
    )
    st.caption(f"Fuente: {data_source_label}")

selected_type = st.session_state.get("property_type_filter", "Todos")
selected_zone = st.session_state.get("zone_filter", "Todas")
budget = int(st.session_state.get("budget_filter", 0))
minimum_surface = int(st.session_state.get("surface_filter", 0))
bedroom_choice = st.session_state.get("bedrooms_filter", "Cualquiera")
minimum_bedrooms = 0 if bedroom_choice == "Cualquiera" else (
    5 if bedroom_choice == "5 o más" else int(bedroom_choice)
)
locality = st.session_state.get("locality_filter", "")

filtered = filter_properties(
    df,
    property_types=None if selected_type == "Todos" else [selected_type],
    zones=None if selected_zone == "Todas" else [selected_zone],
    max_price=None if budget == 0 else budget,
    min_surface=minimum_surface,
    min_bedrooms=minimum_bedrooms,
    locality_query=locality,
)

st.divider()
st.markdown("### Resultados de tu búsqueda")
st.caption(
    f"Se encontraron {len(filtered):,} publicaciones con los criterios seleccionados."
    .replace(",", ".")
)

if filtered.empty:
    st.warning(
        "No encontramos resultados con esos filtros. Prueba aumentando el presupuesto, "
        "reduciendo la superficie mínima o seleccionando «Todos» y «Todas»."
    )
else:
    median_price = filtered["price"].median()
    median_m2 = filtered["price_per_m2"].median()
    median_surface = filtered["surface_total"].median()

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    kpi1.metric(
        "Publicaciones",
        f"{len(filtered):,}".replace(",", "."),
        help="Cantidad de registros que coinciden con tu búsqueda.",
    )
    kpi2.metric(
        "Precio mediano",
        f"USD {median_price:,.0f}".replace(",", "."),
        help="La mitad de las publicaciones tiene un precio menor y la otra mitad, mayor.",
    )
    kpi3.metric(
        "Precio mediano por m²",
        f"USD {median_m2:,.0f}".replace(",", "."),
        help="Mediana del precio dividido por la superficie total de cada publicación.",
    )
    kpi4.metric(
        "Superficie mediana",
        f"{median_surface:,.0f} m²".replace(",", "."),
        help="La mitad de las publicaciones tiene una superficie menor y la otra mitad, mayor.",
    )

    tab_overview, tab_compare, tab_list, tab_help = st.tabs(
        ["Resumen", "Comparar zonas", "Ver publicaciones", "Entender los resultados"]
    )

    with tab_overview:
        st.markdown("#### ¿Cómo se relacionan el precio y la superficie?")
        st.caption(
            "Cada punto representa una publicación. Busca grupos de puntos para comparar "
            "inmuebles de superficies y precios parecidos."
        )
        chart_data = filtered
        if len(chart_data) > 2500:
            chart_data = chart_data.sample(2500, random_state=42)

        scatter = px.scatter(
            chart_data,
            x="surface_total",
            y="price",
            color="property_type",
            hover_data={
                "l2": True,
                "l3": True,
                "rooms": True,
                "bedrooms": True,
                "bathrooms": True,
                "price_per_m2": ":.0f",
            },
            labels={
                "surface_total": "Superficie total (m²)",
                "price": "Precio publicado (USD)",
                "property_type": "Tipo de propiedad",
                "l2": "Zona",
                "l3": "Localidad",
                "price_per_m2": "USD por m²",
            },
            opacity=0.62,
        )
        scatter.update_layout(
            legend_title_text="Tipo de propiedad",
            height=470,
            margin=dict(l=15, r=15, t=20, b=15),
        )
        st.plotly_chart(scatter, use_container_width=True)
        if len(filtered) > len(chart_data):
            st.caption(
                f"Para facilitar la lectura, el gráfico muestra una muestra de "
                f"{len(chart_data):,} puntos. Los indicadores y la tabla consideran "
                f"las {len(filtered):,} publicaciones filtradas.".replace(",", ".")
            )

        st.markdown("#### ¿Cómo se distribuyen los precios?")
        st.caption(
            "La línea dentro de cada caja representa el precio mediano. "
            "La caja muestra la parte central de los precios publicados."
        )
        box = px.box(
            filtered,
            x="property_type",
            y="price",
            color="property_type",
            labels={
                "property_type": "Tipo de propiedad",
                "price": "Precio publicado (USD)",
            },
            points=False,
        )
        box.update_layout(
            showlegend=False,
            height=420,
            margin=dict(l=15, r=15, t=20, b=15),
        )
        st.plotly_chart(box, use_container_width=True)

    with tab_compare:
        st.markdown("#### Compara los precios entre zonas")
        st.write(
            "Esta tabla ordena las zonas según el precio mediano por metro cuadrado "
            "de las publicaciones que cumplen con tu búsqueda."
        )
        by_zone = (
            filtered.groupby("l2", observed=False)
            .agg(
                publicaciones=("price", "size"),
                precio_mediano=("price", "median"),
                precio_m2_mediano=("price_per_m2", "median"),
                superficie_mediana=("surface_total", "median"),
            )
            .reset_index()
            .sort_values("precio_m2_mediano", ascending=False)
        )

        if len(by_zone) > 1:
            zone_chart = px.bar(
                by_zone.sort_values("precio_m2_mediano"),
                x="precio_m2_mediano",
                y="l2",
                orientation="h",
                labels={
                    "l2": "Zona",
                    "precio_m2_mediano": "Precio mediano (USD/m²)",
                },
                hover_data={
                    "publicaciones": True,
                    "precio_mediano": ":,.0f",
                },
            )
            zone_chart.update_layout(height=430, coloraxis_showscale=False)
            st.plotly_chart(zone_chart, use_container_width=True)
        elif len(by_zone) == 1:
            st.info(
                "Tu búsqueda incluye una sola zona. Selecciona «Todas» en el filtro "
                "de zona para comparar varias."
            )

        zone_table = by_zone.rename(
            columns={
                "l2": "Zona",
                "publicaciones": "Publicaciones",
                "precio_mediano": "Precio mediano (USD)",
                "precio_m2_mediano": "Precio mediano (USD/m²)",
                "superficie_mediana": "Superficie mediana (m²)",
            }
        )
        st.dataframe(zone_table, use_container_width=True, hide_index=True)

    with tab_list:
        st.markdown("#### Publicaciones que coinciden con tu búsqueda")
        st.caption(
            "Se muestran hasta 100 registros, ordenados desde el menor precio. "
            "No son anuncios vigentes ni contactos de vendedores."
        )
        display_columns = [
            "property_type",
            "l2",
            "l3",
            "price",
            "surface_total",
            "price_per_m2",
            "rooms",
            "bedrooms",
            "bathrooms",
        ]
        table = (
            filtered[display_columns]
            .sort_values("price", ascending=True)
            .head(100)
            .rename(
                columns={
                    "property_type": "Tipo de propiedad",
                    "l2": "Zona",
                    "l3": "Localidad",
                    "price": "Precio publicado (USD)",
                    "surface_total": "Superficie (m²)",
                    "price_per_m2": "Precio por m² (USD)",
                    "rooms": "Ambientes",
                    "bedrooms": "Dormitorios",
                    "bathrooms": "Baños",
                }
            )
        )
        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Precio publicado (USD)": st.column_config.NumberColumn(format="$%.0f"),
                "Superficie (m²)": st.column_config.NumberColumn(format="%.0f m²"),
                "Precio por m² (USD)": st.column_config.NumberColumn(format="$%.0f"),
            },
        )

        csv_bytes = filtered[display_columns].to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Descargar todos los resultados filtrados (CSV)",
            data=csv_bytes,
            file_name="radar_inmobiliario_resultados.csv",
            mime="text/csv",
        )

    with tab_help:
        st.markdown("#### ¿Qué significa cada indicador?")
        st.markdown(
            "- **Publicaciones:** cuántos registros coinciden con los filtros.\n"
            "- **Precio mediano:** valor central de los precios. Es menos sensible a "
            "valores extremos que el promedio.\n"
            "- **Precio mediano por m²:** referencia para comparar publicaciones de "
            "distintas superficies.\n"
            "- **Superficie mediana:** tamaño central de las propiedades filtradas."
        )

        st.markdown("#### ¿Cómo leer los gráficos?")
        st.markdown(
            "- **Gráfico de puntos:** cada punto es una publicación. Los puntos más a "
            "la derecha representan superficies mayores; los más arriba, precios mayores.\n"
            "- **Gráfico de cajas:** la línea central es la mediana. La caja representa "
            "el tramo central de los precios de cada tipo de propiedad.\n"
            "- **Comparación de zonas:** permite observar diferencias descriptivas entre "
            "las zonas que tienen publicaciones en la búsqueda."
        )

        st.markdown("#### ¿De dónde salen los datos?")
        st.write(
            "Se utilizan publicaciones históricas de propiedades en Argentina. "
            "El análisis conserva registros de venta con precios expresados en USD."
        )

        st.markdown("#### ¿Qué debes tener en cuenta?")
        st.write(
            "Una publicación histórica puede haber sido retirada o modificada. "
            "Los precios publicados no necesariamente son los precios finales de una "
            "transacción. El precio por metro cuadrado tampoco considera por sí solo "
            "antigüedad, estado, calidad constructiva ni otras características."
        )

st.divider()
st.caption(
    "Radar Inmobiliario · Herramienta de exploración de datos históricos. "
    "No confirma disponibilidad ni reemplaza una tasación profesional."
)
