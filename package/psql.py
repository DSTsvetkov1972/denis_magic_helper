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

def get_goods(name_beggining):

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        sql = f"SELECT * FROM goods WHERE UPPER(good COLLATE \"ru-RU-x-icu\") LIKE '{name_beggining.upper()}%'"

        cur = conn.cursor()
        cur.execute(sql)
        goods = cur.fetchall()
        res = [f"{good[0]}, {good[2]} ({good[1]})" for good in goods]

        return res



if __name__ == '__main__':
    get_goods('Тома')