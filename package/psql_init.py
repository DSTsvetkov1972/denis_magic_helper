import os
from pathlib import Path

import pandas as pd
import psycopg
from dotenv import load_dotenv

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

# Ищем .env рядом со скриптом и в корне проекта
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# Собираем URL через URL.create — безопасно экранирует спецсимволы в пароле
url = URL.create(
    drivername="postgresql+psycopg",           # psycopg 3 через SQLAlchemy
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)


with psycopg.connect(
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    dbname=os.getenv("DB_NAME"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD")
) as conn:

# Запись DataFrame через SQLAlchemy engine
    engine = create_engine(url, future=True)

    df = pd.read_excel(r"c:\Users\tsvetkovds\Downloads\1.xlsx")
    print(df.head())
    print("Строк:", len(df))

    df.to_sql(
        "goods",
        engine,
        if_exists="replace",
        index=False,
        method="multi",      # быстрее для больших файлов
        chunksize=1000,
    )

    print("Готово: таблица 'goods' записана.")