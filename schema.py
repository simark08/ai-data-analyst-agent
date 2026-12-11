import os

import mysql.connector
from dotenv import load_dotenv

load_dotenv()

conn = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
)
cursor = conn.cursor()

cursor.execute("SHOW TABLES")
tables = [row[0] for row in cursor.fetchall()]

for table in tables:
    print(f"\nTable: {table}")
    cursor.execute(f"DESCRIBE {table}")
    for column in cursor.fetchall():
        print(f"  {column[0]} ({column[1]})")

cursor.close()
conn.close()