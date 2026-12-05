import psycopg2
from contextlib import closing
from psycopg2.extras import RealDictCursor
from config import Config


def get_connection():
    return psycopg2.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        connect_timeout=3
    )


def init_db():
    with closing(get_connection()) as conn:
        with conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS products (
                        id SERIAL PRIMARY KEY,
                        name VARCHAR(255) NOT NULL,
                        price NUMERIC(10, 2) NOT NULL
                    );
                """)


def check_db():
    try:
        with closing(get_connection()) as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1;")
                return cursor.fetchone()[0] == 1

    except psycopg2.Error:
        return False

def get_products():
    with closing(get_connection()) as conn:
        with conn.cursor(
            cursor_factory=RealDictCursor
        ) as cursor:

            cursor.execute("""
                SELECT id, name, price
                FROM products
                ORDER BY id;
            """)

            return [dict(row) for row in cursor.fetchall()]

def create_product(name, price):
    with closing(get_connection()) as conn:
        with conn:
            with conn.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:

                cursor.execute("""
                    INSERT INTO products (name, price)
                    VALUES (%s, %s)
                    RETURNING id, name, price;
                """, (name, price))

                return dict(cursor.fetchone())