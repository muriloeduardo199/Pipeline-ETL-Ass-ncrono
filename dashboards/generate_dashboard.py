from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from dotenv import load_dotenv

load_dotenv()

SQLALCHEMY_URL = os.getenv("SQLALCHEMY_URL", "postgresql+psycopg2://airflow:airflow@localhost:5432/analytics")
OUTPUT_DIR = Path(__file__).parent / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_frames(engine):
    products = pd.read_sql("select * from products", engine)
    metrics = pd.read_sql("select * from product_metrics", engine)
    return products, metrics


def build_figures(products: pd.DataFrame, metrics: pd.DataFrame):
    by_category = (
        products.groupby("category")
        .agg(avg_price=("price", "mean"), avg_rating=("rating", "mean"), total=("product_id", "count"))
        .reset_index()
    )
    fig_price = px.bar(by_category, x="category", y="avg_price", title="Preço médio por categoria")
    fig_rating = px.bar(by_category, x="category", y="avg_rating", title="Rating médio por categoria")
    fig_stock = px.histogram(products, x="stock", nbins=20, title="Distribuição de estoque")
    fig_metric_trend = px.line(
        metrics.sort_values("recorded_at"),
        x="recorded_at",
        y="avg_price",
        color="category",
        title="Evolução de preço médio por categoria",
    )
    return [fig_price, fig_rating, fig_stock, fig_metric_trend]


def render_dashboard(figures):
    html_parts = [fig.to_html(full_html=False, include_plotlyjs="cdn") for fig in figures]
    template = """
    <html>
      <head>
        <meta charset="utf-8">
        <title>Produtos - Dashboard</title>
        <style>
          body { font-family: Arial, sans-serif; margin: 24px; background: #f7f9fb; }
          h1 { color: #0c314b; }
          .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 18px; }
          .card { background: #fff; border-radius: 8px; padding: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.08); }
        </style>
      </head>
      <body>
        <h1>Produtos - Dashboard</h1>
        <div class="grid">
          {cards}
        </div>
      </body>
    </html>
    """
    cards = "\n".join(f'<div class="card">{part}</div>' for part in html_parts)
    return template.format(cards=cards)


def main():
    engine = create_engine(SQLALCHEMY_URL, future=True)
    products, metrics = load_frames(engine)
    figures = build_figures(products, metrics)
    html = render_dashboard(figures)
    output_file = OUTPUT_DIR / "dashboard.html"
    output_file.write_text(html, encoding="utf-8")
    print(f"Dashboard salvo em {output_file}")


if __name__ == "__main__":
    main()
