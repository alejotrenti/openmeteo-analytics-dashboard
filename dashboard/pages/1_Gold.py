import streamlit as st
import plotly.express as px
import sys
import os

sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            ".."
        )
    )
)

from db import run_query

st.set_page_config(
    page_title="OpenMeteo Analytics",
    page_icon="🌦️",
    layout="wide"
)

# ----------------------------------
# DATOS
# ----------------------------------

@st.cache_data(ttl=3600)
def load_data():
    query = "SELECT * FROM gold.weather_summary"
    return run_query(query)

df = load_data()

# ----------------------------------
# SIDEBAR
# ----------------------------------

st.sidebar.title("🌦️ OpenMeteo Analytics")

st.sidebar.success(
    "Actualización cada hora"
)

selected_city = st.sidebar.selectbox(
    "Seleccionar ciudad",
    ["Todas"] + list(df["city"].unique())
)

if selected_city != "Todas":
    df = df[df["city"] == selected_city]

# ----------------------------------
# HEADER
# ----------------------------------

st.title("Análisis Climático de Ciudades Argentinas")

st.markdown("""
Dashboard desarrollado sobre una arquitectura
**Bronze → Silver → Gold**
utilizando:

- Apache Airflow
- PostgreSQL
- Python
- Pandas
- Streamlit
""")

st.divider()

# ----------------------------------
# KPIs
# ----------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Temp. máxima promedio",
    f"{df['avg_temp_max'].mean():.2f} °C"
)

col2.metric(
    "Precipitación total",
    f"{df['total_precipitation'].sum():.2f} mm"
)

col3.metric(
    "Ciudades",
    df["city"].nunique()
)

col4.metric(
    "Días lluviosos",
    int(df["rainy_days"].sum())
)

st.divider()

# ----------------------------------
# INSIGHTS
# ----------------------------------

col5, col6, col7 = st.columns(3)

col5.metric(
    "Ciudad más lluviosa",
    df.loc[
        df["rainy_days"].idxmax(),
        "city"
    ]
)

col6.metric(
    "Mayor temperatura",
    f"{df['max_temp_max'].max():.1f} °C"
)

col7.metric(
    "Menor temperatura",
    f"{df['min_temp_min'].min():.1f} °C"
)

st.divider()

# ----------------------------------
# GRÁFICOS
# ----------------------------------

col1, col2 = st.columns(2)

with col1:

    fig = px.bar(
        df,
        x="city",
        y="avg_temp_max",
        title="Temperatura máxima promedio"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    fig2 = px.bar(
        df,
        x="city",
        y="total_precipitation",
        title="Precipitación acumulada"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

col3, col4 = st.columns(2)

with col3:

    fig3 = px.bar(
        df,
        x="city",
        y="rainy_days",
        title="Días lluviosos"
    )

    st.plotly_chart(
        fig3,
        use_container_width=True
    )

with col4:

    fig4 = px.bar(
        df,
        x="city",
        y="temp_range",
        title="Amplitud térmica"
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )

st.divider()

# ----------------------------------
# TABLA
# ----------------------------------

st.subheader("Datos Gold")

st.dataframe(
    df,
    use_container_width=True
)

st.download_button(
    "Descargar CSV",
    df.to_csv(index=False),
    "weather_summary.csv",
    "text/csv"
)