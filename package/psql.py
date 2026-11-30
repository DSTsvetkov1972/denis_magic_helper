import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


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
        res = [f"{good[2]} ({good[0]} арт.{good[1]})" for good in goods]

        return res


def add_good_to_order(payload):
    user_id, user_first_name, user_last_name, good, qty, unit = payload.split('|')


    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        cur = conn.cursor()

        sql = f"DELETE FROM orders WHERE user_id='{user_id}' AND good='{good}'"
        cur.execute(sql)

        sql = (f"INSERT INTO orders (user_id, user_first_name, user_last_name, good, qty, unit, updated_at) "
               f"VALUES ('{user_id}', '{user_first_name}', '{user_last_name}', '{good}', '{qty}', '{unit}', NOW())")
        cur.execute(sql)

        sql = f"UPDATE orders SET updated_at = NOW() WHERE user_id = '{user_id}'"
        cur.execute(sql)

def get_order(user_id):


    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        cur = conn.cursor()

        sql = f"SELECT DISTINCT user_id, user_first_name, user_last_name, updated_at FROM orders WHERE user_id = '{user_id}'"
        cur.execute(sql)
        res = cur.fetchall()[0]

        order_info = (
            f"{res[0]}\n"
            f"{res[1]} {res[2]}\n"
            f"{res[3].strftime('%Y-%m-%d %H:%M:%S')}")

        sql = f"SELECT good, qty, unit FROM orders WHERE user_id='{user_id}' ORDER BY good"
        cur.execute(sql)
        res = cur.fetchall()
        goods = ";\n".join(
            [f"✓ {good_info[0]} - {good_info[1]}{good_info[2]}" for good_info in res])

        answer = f"{ '='*20}\n{order_info}\n{ '='*25}\n{goods}."
        return answer



if __name__ == '__main__':
    get_order('109967565')