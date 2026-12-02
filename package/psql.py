import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv


# Ищем .env рядом со скриптом и в корне проекта
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

def get_goods(wish_good):

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        sql = f"SELECT category, articul, good FROM goods WHERE UPPER(good COLLATE \"ru-RU-x-icu\") LIKE '{wish_good.upper()}%' OR UPPER(good COLLATE \"ru-RU-x-icu\") LIKE 'МКРЗЛН, {wish_good.upper()}%'"

        cur = conn.cursor()
        cur.execute(sql)
        goods = cur.fetchall()
        res = [(good[0], good[1], good[2]) for good in goods]

        return res


def add_good_to_order(order_id, category, articul, good, qty, unit):

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        cur = conn.cursor()

        sql = f"DELETE FROM order_items WHERE order_id='{order_id}' AND good='{good}'"
        cur.execute(sql)

        sql = (f"INSERT INTO order_items (order_id, category, articul, good, qty, unit) "
               f"VALUES ('{order_id}', '{category}', '{articul}', '{good}', '{qty}', '{unit}')")

        cur.execute(sql)

        sql = f"UPDATE order_states SET updated_at = NOW() WHERE order_id = '{order_id}'"
        cur.execute(sql)


def get_order_info(order_id):

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        cur = conn.cursor()


        sql = f"SELECT updated_at, user_first_name, user_last_name, order_rem FROM order_states WHERE order_id = '{order_id}'"
        cur.execute(sql)
        order_state = cur.fetchall()[0]
        print(order_state)

        sql = f"SELECT category, articul, good, qty, unit FROM order_items WHERE order_id='{order_id}' ORDER BY good"
        cur.execute(sql)
        order_items = cur.fetchall()

        return {
            "order_id": order_id,
            "order_state": order_state,
            "order_items": order_items
            }


    
def ensure_new_order(user_id, user_first_name, user_last_name):

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        cur = conn.cursor()

        sql = f"SELECT * FROM order_states WHERE user_id='{user_id}' AND order_state='creating'"
        cur.execute(sql)
        res = cur.fetchall()

        if res:
            return
        else:
            sql = (f"INSERT INTO order_states (user_id, user_first_name, user_last_name) "
                   f"VALUES ('{user_id}', '{user_first_name}', '{user_last_name}')")
        cur.execute(sql)


def get_creating_order_id(user_id):

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        cur = conn.cursor()

        sql = f"SELECT * FROM order_states WHERE user_id='{user_id}' AND order_state='creating'"
        cur.execute(sql)
        res = cur.fetchone()[0]

        return res


def add_rem_to_order(order_id, order_rem):

    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:

        cur = conn.cursor()

        sql = f"UPDATE order_states SET order_rem = '{order_rem}', updated_at = NOW() WHERE order_id='{order_id}'"
        cur.execute(sql)

        sql = f"UPDATE order_states SET updated_at = NOW() WHERE order_id = '{order_id}'"
        cur.execute(sql)


def del_item(order_id, good):
    with psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    ) as conn:
        sql = f"UPDATE order_states SET updated_at = NOW() WHERE order_id = '{order_id}'"
        cur.execute(sql)

if __name__ == '__main__':
    print(get_order_info(2))