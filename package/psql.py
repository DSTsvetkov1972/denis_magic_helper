import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from colorama import Fore 

# Ищем .env рядом со скриптом и в корне проекта
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


def get_conn():
    return psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


def get_goods(wish_good):

    with get_conn() as conn:

        sql = f"SELECT category, articul, good FROM goods WHERE UPPER(good COLLATE \"ru-RU-x-icu\") LIKE '{wish_good.upper()}%' OR UPPER(good COLLATE \"ru-RU-x-icu\") LIKE 'МКРЗЛН, {wish_good.upper()}%'"

        cur = conn.cursor()
        cur.execute(sql)
        rows = cur.fetchall()

        if rows:
            return (True, rows)
        else:
            return (False, f"🤔 Не удалось найти в каталоге позицию начинающуюся на {wish_good}\n Поищите в разделах каталога!")

def get_good_categories():

    with get_conn() as conn:
        cur = conn.cursor()
        sql = "SELECT DISTINCT category FROM goods ORDER BY category"
        cur.execute(sql)
        rows = cur.fetchall()
        categories = [category[0] for category in  rows]

        return categories


def get_category_goods(category):

    with get_conn() as conn:
        cur = conn.cursor()
        sql = f"SELECT articul, good FROM goods WHERE category = '{category}' ORDER BY good"
        cur.execute(sql)
        rows = cur.fetchall()
        goods = [f"{good[1]} (арт.{good[0]})" for good in rows]

        return '\n'.join(goods)



def add_good_to_order(order_id, category, articul, good, qty, unit):

    with get_conn() as conn:

        cur = conn.cursor()

        sql = f"DELETE FROM order_items WHERE order_id='{order_id}' AND good='{good}'"
        cur.execute(sql)

        sql = (f"INSERT INTO order_items (order_id, category, articul, good, qty, unit) "
               f"VALUES ('{order_id}', '{category}', '{articul}', '{good}', '{qty}', '{unit}')")

        cur.execute(sql)

        sql = f"UPDATE order_states SET updated_at = NOW() WHERE order_id = '{order_id}'"
        cur.execute(sql)


def get_order_info(order_id):

    with get_conn() as conn:

        cur = conn.cursor()


        sql = f"SELECT order_id,user_id,user_first_name,user_last_name,order_state,order_rem,updated_at FROM order_states WHERE order_id = '{order_id}'"
        cur.execute(sql)
        row = cur.fetchone()
        
        sql = f"SELECT category, articul, good, qty, unit FROM order_items WHERE order_id='{order_id}' ORDER BY good"
        cur.execute(sql)
        order_items = cur.fetchall()

        return {
            "order_id": order_id,
            "order_state": {
               "order_id": row[0],
               "user_id": row[1],
               "user_first_name": row[2],
               "user_last_name": row[3],
               "order_state":row[4],
               "order_rem":row[5],
               "updated_at": row[6]
               },
            "order_items": order_items
            }


    
def ensure_new_order(user_id, user_first_name, user_last_name):

    with get_conn() as conn:

        cur = conn.cursor()

        sql = f"SELECT order_id FROM order_states WHERE user_id='{user_id}' AND order_state='creating'"
        cur.execute(sql)
        rows = cur.fetchall()

        if not rows:
            sql = (f"INSERT INTO order_states (user_id, user_first_name, user_last_name) "
                   f"VALUES ('{user_id}', '{user_first_name}', '{user_last_name}')")
            cur.execute(sql)

        sql = f"SELECT order_id FROM order_states WHERE user_id='{user_id}' AND order_state='creating'"
        cur.execute(sql)
        return cur.fetchone()[0]
    



def add_rem_to_order(order_id, order_rem):

    with get_conn() as conn:

        cur = conn.cursor()

        sql = f"UPDATE order_states SET order_rem = '{order_rem}', updated_at = NOW() WHERE order_id='{order_id}'"
        cur.execute(sql)

        sql = f"UPDATE order_states SET updated_at = NOW() WHERE order_id = '{order_id}'"
        cur.execute(sql)



def get_current_order_id(user_id):

    with get_conn() as conn:
        cur = conn.cursor()
        sql = f"SELECT order_id FROM order_states WHERE user_id='{user_id}' AND order_state='creating'"
        cur.execute(sql)

        rows = cur.fetchone()
        if rows:
            return rows[0]
        else:
            return None


def create_new_order(order_id):
    
    order_info = get_order_info(order_id)

    current_order_id = get_current_order_id(order_info['order_state']['user_id'])
    current_order_info = get_order_info(current_order_id)
    current_order_state = current_order_info['order_state']

    if current_order_info['order_items'] or current_order_state['order_rem']:
        with get_conn() as conn:
            cur = conn.cursor()
            sql = f"UPDATE order_states SET order_state='archive', updated_at = NOW() WHERE order_id = '{current_order_state['order_id']}'"
            cur.execute(sql)

        user_id = current_order_state['user_id']
        user_first_name = current_order_state['user_first_name']
        user_last_name = current_order_state['user_last_name']

        new_order_id = ensure_new_order(user_id, user_first_name, user_last_name)
        return new_order_id
    else:
        return current_order_id


def copy_order(order_id):

    new_order_id = create_new_order(order_id)

    with get_conn() as conn:
        cur = conn.cursor()
        sql = (f"INSERT INTO order_items ( \n"
            f"    SELECT {new_order_id} AS order_id, category, articul, good, qty, unit \n"
            f"    FROM order_items WHERE order_id={order_id})")
        cur.execute(sql)

        sql = (f"UPDATE order_states\n"
            f"SET order_rem = (SELECT order_rem FROM order_states WHERE order_id={order_id})\n"
            f"WHERE order_id={new_order_id}")
        cur.execute(sql)

    return new_order_id

def get_del_item(order_id, articul):
    with get_conn() as conn:
        sql = f"SELECT order_id, category, articul, good, qty, unit FROM order_items WHERE order_id = '{order_id}' AND articul = '{articul}'"
        cur = conn.cursor()
        cur.execute(sql)
        row = cur.fetchone()

    if row:
        order_id = row[0]
        good = row[3]
        qty = row[4]
        unit = row[5]
        return (True, f'Удалить из заказа {order_id}:\n {good} (арт.{articul}) - {qty}{unit}') 
    
    else:
        return (False, f'❌ В заказе {order_id} нет позиции арт.{articul}')

def del_item(order_id, articul):
    with get_conn() as conn:
        sql = f"DELETE FROM order_items WHERE order_id = {order_id} AND articul = '{articul}'"
        cur = conn.cursor()
        cur.execute(sql)

def del_rem(order_id):
    with get_conn() as conn:
        sql = f"UPDATE order_states SET order_rem = '' WHERE order_id = {order_id}"
        cur = conn.cursor()
        cur.execute(sql)        

if __name__ == '__main__':
    print(get_category_goods('Овощи'))