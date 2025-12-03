from __future__ import annotations

from typing import Iterable

from sqlalchemy.engine import Engine

from .db import ensure_tables, insert_metrics, upsert_products


def load(engine: Engine, products: Iterable[dict], metrics: Iterable[dict]) -> None:
    ensure_tables(engine)
    upsert_products(engine, products)
    insert_metrics(engine, metrics)
