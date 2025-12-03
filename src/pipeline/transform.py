from __future__ import annotations

from datetime import datetime, timezone
from statistics import mean
from typing import Any


def normalize_products(raw: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    now = datetime.now(timezone.utc)

    for product in raw:
        normalized.append(
            {
                "product_id": product.get("id"),
                "title": product.get("title") or product.get("name"),
                "category": product.get("category", "unknown"),
                "price": float(product.get("price", 0)),
                "rating": float(product.get("rating", 0)),
                "brand": product.get("brand") or "unknown",
                "stock": int(product.get("stock", 0)),
                "updated_at": now,
            }
        )
    return normalized


def compute_metrics(products: list[dict[str, Any]]) -> list[dict[str, Any]]:
    metrics: list[dict[str, Any]] = []
    timestamp = datetime.now(timezone.utc)
    if not products:
        return metrics

    categories: dict[str, list[float]] = {}
    for product in products:
        categories.setdefault(product["category"], []).append(product["price"])

    for category, prices in categories.items():
        metrics.append(
            {
                "category": category,
                "avg_price": mean(prices),
                "max_price": max(prices),
                "min_price": min(prices),
                "recorded_at": timestamp,
            }
        )
    return metrics


def transform(raw: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    products = normalize_products(raw)
    metrics = compute_metrics(products)
    return products, metrics
