import streamlit as st

st.set_page_config(
    page_title="Dashboard sobre datos climáticos",
    page_icon="🌦️",
    layout="wide"
)

st.title("🌦️ Dashboard")

st.markdown("""
Bienvenido al dashboard del proyecto de Data Engineering.

Este sistema muestra datos procesados en arquitectura **Bronze → Silver → Gold**.
""")

st.sidebar.success("Seleccioná una sección arriba 👆")