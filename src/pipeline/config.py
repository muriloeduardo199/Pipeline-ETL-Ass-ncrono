import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass
class Settings:
    api_base_url: str
    api_page_size: int
    api_total_pages: int
    postgres_conn_id: str
    sqlalchemy_url: str | None = None


def get_settings() -> Settings:
    return Settings(
        api_base_url=os.getenv("API_BASE_URL", "https://dummyjson.com/products"),
        api_page_size=int(os.getenv("API_PAGE_SIZE", "50")),
        api_total_pages=int(os.getenv("API_TOTAL_PAGES", "2")),
        postgres_conn_id=os.getenv("POSTGRES_CONN_ID", "postgres_default"),
        sqlalchemy_url=os.getenv("SQLALCHEMY_URL"),
    )
