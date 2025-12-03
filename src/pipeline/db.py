from __future__ import annotations

import contextlib
from typing import Iterable

from sqlalchemy import MetaData, Table, Column, Integer, String, Float, DateTime, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.engine import Engine, create_engine
from sqlalchemy.orm import registry

mapper_registry = registry()
metadata_obj: MetaData = mapper_registry.metadata

products_table = Table(
    "products",
    metadata_obj,
    Column("product_id", Integer, primary_key=True),
    Column("title", String(255), nullable=False),
    Column("category", String(100), nullable=False, index=True),
    Column("price", Float, nullable=False),
    Column("rating", Float, nullable=True),
    Column("brand", String(100), nullable=True),
    Column("stock", Integer, nullable=True),
    Column("updated_at", DateTime(timezone=True), nullable=False, server_default=text("NOW()")),
    schema=None,
)

metrics_table = Table(
    "product_metrics",
    metadata_obj,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("category", String(100), nullable=False, index=True),
    Column("avg_price", Float, nullable=False),
    Column("max_price", Float, nullable=False),
    Column("min_price", Float, nullable=False),
    Column("recorded_at", DateTime(timezone=True), nullable=False, server_default=text("NOW()")),
    schema=None,
)


def ensure_tables(engine: Engine) -> None:
    metadata_obj.create_all(engine)


def make_engine(sqlalchemy_url: str) -> Engine:
    return create_engine(sqlalchemy_url, pool_pre_ping=True, pool_recycle=1800, future=True)


def upsert_products(engine: Engine, rows: Iterable[dict]) -> None:
    values = list(rows)
    if not values:
        return
    stmt = insert(products_table).values(values)
    update_cols = {c.name: stmt.excluded[c.name] for c in products_table.c if c.name != "product_id"}
    stmt = stmt.on_conflict_do_update(index_elements=[products_table.c.product_id], set_=update_cols)
    with engine.begin() as conn:
        conn.execute(stmt)


def insert_metrics(engine: Engine, rows: Iterable[dict]) -> None:
    values = list(rows)
    if not values:
        return
    with engine.begin() as conn:
        conn.execute(insert(metrics_table).values(values))


@contextlib.contextmanager
def airflow_engine(postgres_hook) -> Engine:
    uri = postgres_hook.get_uri()
    engine = make_engine(uri)
    try:
        yield engine
    finally:
        engine.dispose()
