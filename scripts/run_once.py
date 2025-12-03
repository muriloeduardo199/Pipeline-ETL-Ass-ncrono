from __future__ import annotations

import asyncio
import os

from dotenv import load_dotenv

from src.pipeline.api_client import fetch_products
from src.pipeline.config import get_settings
from src.pipeline.db import make_engine, ensure_tables
from src.pipeline.load import load
from src.pipeline.transform import transform

load_dotenv()


def main():
    settings = get_settings()
    sqlalchemy_url = settings.sqlalchemy_url or os.getenv(
        "SQLALCHEMY_URL", "postgresql+psycopg2://airflow:airflow@localhost:5432/analytics"
    )
    raw = asyncio.run(fetch_products(settings.api_base_url, settings.api_total_pages, settings.api_page_size))
    products, metrics = transform(raw)
    engine = make_engine(sqlalchemy_url)
    ensure_tables(engine)
    load(engine, products, metrics)
    engine.dispose()
    print(f"Carregados {len(products)} produtos e {len(metrics)} métricas para Postgres.")


if __name__ == "__main__":
    main()
