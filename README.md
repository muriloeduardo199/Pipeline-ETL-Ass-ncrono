# Pipeline ETL Assíncrono (Airflow + Python + Postgres)

Projeto de engenharia de dados que mostra um pipeline moderno:

- Baixa dados de API pública de forma assíncrona (aiohttp)
- Transforma e gera métricas
- Grava em Postgres com upsert idempotente
- Orquestração com Airflow (DAG `async_api_to_postgres`)
- Dashboard simples em Plotly gerado a partir do banco

## Visão rápida
- Código principal: `dags/etl_async_api_to_postgres.py`
- ETL puro (reutilizável fora do Airflow): `src/pipeline/*`
- Execução rápida sem Airflow para testar: `python scripts/run_once.py`
- Dashboard: `python dashboards/generate_dashboard.py` (gera `dashboards/output/dashboard.html`)

## Requisitos
- Docker + Docker Compose **ou** Python 3.11+ local
- Make sure portas 5432 (Postgres) e 8080 (Airflow web) estão livres.

## Subindo com Docker Compose
1. Copie variáveis:
   ```bash
   cp .env.example .env
   ```
2. Suba serviços:
   ```bash
   docker compose up airflow-init
   docker compose up -d
   ```
3. Airflow UI: http://localhost:8080 (user `admin` / `admin`).
4. A DAG `async_api_to_postgres` usa a conexão `postgres_default` já criada pelo `airflow-init` apontando para o Postgres interno (`analytics` DB).

## Rodando local (sem Airflow)
1. Crie e configure Postgres (pode usar o mesmo do Compose ou local).
2. Ajuste `SQLALCHEMY_URL` no `.env` (ex.: `postgresql+psycopg2://airflow:airflow@localhost:5432/analytics`).
3. Instale deps (fora de Docker):
   ```bash
   pip install -r requirements.txt --constraint https://raw.githubusercontent.com/apache/airflow/constraints-2.9.2/constraints-3.11.txt
   ```
4. Execute:
   ```bash
   python scripts/run_once.py
   ```

## Dashboard
1. Certifique-se de que as tabelas `products` e `product_metrics` têm dados.
2. Gere HTML:
   ```bash
   python dashboards/generate_dashboard.py
   ```
3. Abra `dashboards/output/dashboard.html` no navegador.

## Como a DAG funciona
- **extract_api**: usa `aiohttp` para buscar páginas em paralelo de `https://dummyjson.com/products` (parametrizável via `.env`).
- **transform_data**: normaliza colunas e calcula métricas por categoria.
- **load_postgres**: cria tabelas se necessário e faz upsert para `products` + insere histórico em `product_metrics`.
- Idempotência: chave primária em `products.product_id` com `ON CONFLICT DO UPDATE`.
- Configurações lidas de `.env` via `src/pipeline/config.py`.

## Estrutura
```
.
├─ dags/
│  └─ etl_async_api_to_postgres.py   # DAG Airflow
├─ src/pipeline/
│  ├─ api_client.py                  # fetch assíncrono
│  ├─ config.py                      # settings (.env)
│  ├─ db.py                          # modelos SQLAlchemy e upsert
│  ├─ load.py                        # carga idempotente
│  └─ transform.py                   # limpeza + métricas
├─ dashboards/generate_dashboard.py  # gera dashboard Plotly
├─ scripts/run_once.py               # roda o ETL fora do Airflow
├─ docker-compose.yml                # Airflow + Postgres + Redis
└─ requirements.txt
```

## Personalização
- Mude a API: edite `API_BASE_URL`, `API_PAGE_SIZE`, `API_TOTAL_PAGES` no `.env`.
- Conexão Postgres usada na DAG: `POSTGRES_CONN_ID` (default `postgres_default`).
- Ajuste schema/tabelas em `src/pipeline/db.py` caso queira novas colunas.

## Próximos passos
- Adicionar testes unitários para transformações.
- Programar validações de qualidade (ex.: checar preços > 0) e alerts via Airflow.
- Incluir ferramenta de catálogo/linhagem (ex.: OpenLineage) se necessário.
