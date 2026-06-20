import pandas as pd
from datetime import datetime

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.sensors.external_task import ExternalTaskSensor
from sqlalchemy import create_engine, text

DB_URI = "postgresql+psycopg2://airflow:airflow@postgres:5432/airflow_db"


def _get_engine():
    return create_engine(DB_URI)


def transformar_gold():

    engine = _get_engine()

    # -----------------------------
    # 1. LEER SILVER
    # -----------------------------
    query = text("""
        SELECT *
        FROM silver.weather
    """)

    with engine.connect() as conn:
        df = pd.read_sql(query, conn)

    if df.empty:
        print("No hay datos en silver")
        return

    print(f"Registros silver leídos: {len(df)}")

    # -----------------------------
    # 2. FEATURE ENGINEERING
    # -----------------------------
    df["is_rainy_day"] = (
        df["precipitation"].fillna(0) > 0
    )

    # cantidad de días analizados
    total_days = (
        df.groupby("city")
        .size()
        .rename("total_days")
    )

    # -----------------------------
    # 3. AGREGACIONES
    # -----------------------------
    gold_df = df.groupby("city").agg(
        avg_temp_max=("temperature_max", "mean"),
        avg_temp_min=("temperature_min", "mean"),
        max_temp_max=("temperature_max", "max"),
        min_temp_min=("temperature_min", "min"),
        total_precipitation=("precipitation", "sum"),
        max_precipitation=("precipitation", "max"),
        rainy_days=("is_rainy_day", "sum")
    ).reset_index()

    # -----------------------------
    # 4. MÉTRICAS NUEVAS
    # -----------------------------
    gold_df = gold_df.merge(
        total_days,
        on="city"
    )

    # amplitud térmica
    gold_df["temp_range"] = (
        gold_df["avg_temp_max"]
        - gold_df["avg_temp_min"]
    )

    # porcentaje de lluvia
    gold_df["rain_percentage"] = (
        gold_df["rainy_days"]
        / gold_df["total_days"]
        * 100
    )

    # fecha de actualización
    gold_df["generated_at"] = datetime.now()

    # -----------------------------
    # 5. LIMPIEZA
    # -----------------------------
    gold_df = gold_df.round(2)

    # -----------------------------
    # 6. ESCRITURA
    # -----------------------------
    gold_df.to_sql(
        name="weather_summary",
        schema="gold",
        con=engine,
        if_exists="replace",
        index=False
    )

    print("GOLD generado correctamente")
    print(gold_df)

# ─────────────────────────────
# DAG
# ─────────────────────────────
with DAG(
    dag_id="openmeteo_gold",
    start_date=datetime(2026, 6, 1),
    schedule="@hourly",
    catchup=False,
    is_paused_upon_creation=False,
    max_active_runs=1,
) as dag:

    wait_silver = ExternalTaskSensor(
        task_id="wait_silver",
        external_dag_id="openmeteo_silver",
        external_task_id="transformar_silver",
        allowed_states=["success"],
        timeout=600,
        poke_interval=30,
        mode="poke"
    )

    transformar_gold_task = PythonOperator(
        task_id="transformar_gold",
        python_callable=transformar_gold,
    )

    wait_silver >> transformar_gold_task