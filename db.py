import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def get_schema():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]

    lines = []
    for table in tables:
        cursor.execute(f"DESCRIBE {table}")
        columns = [f"{col[0]} ({col[1]})" for col in cursor.fetchall()]
        lines.append(f"Table {table}: " + ", ".join(columns))

    cursor.close()
    conn.close()
    return "\n".join(lines)


if __name__ == "__main__":
    print(get_schema())