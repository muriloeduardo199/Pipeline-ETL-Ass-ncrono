from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Any

from airflow.decorators import dag, task
from airflow.hooks.base import BaseHook
from airflow.providers.postgres.hooks.postgres import PostgresHook

from src.pipeline.api_client import fetch_products
from src.pipeline.config import get_settings
from src.pipeline.load import load
from src.pipeline.transform import transform
from src.pipeline.db import airflow_engine


@dag(
    dag_id="async_api_to_postgres",
    schedule="@daily",
    start_date=datetime(2024, 7, 1),
    catchup=False,
    tags=["etl", "async", "api", "postgres"],
    description="Assíncrono: baixa produtos de API pública, transforma e grava em Postgres.",
)
def async_api_to_postgres():
    settings = get_settings()

    @task(task_id="extract_api")
    def extract() -> list[dict[str, Any]]:
        return asyncio.run(
            fetch_products(
                settings.api_base_url,
                total_pages=settings.api_total_pages,
                page_size=settings.api_page_size,
            )
        )

    @task(task_id="transform_data")
    def transform_task(raw: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
        products, metrics = transform(raw)
        return {"products": products, "metrics": metrics}

    @task(task_id="load_postgres")
    def load_task(payload: dict[str, list[dict[str, Any]]]) -> None:
        hook = PostgresHook(postgres_conn_id=settings.postgres_conn_id)
        with airflow_engine(hook) as engine:
            load(engine, payload["products"], payload["metrics"])

    raw = extract()
    cleaned = transform_task(raw)
    load_task(cleaned)


async_api_to_postgres()
