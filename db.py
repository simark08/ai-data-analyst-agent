import os
import re

import mysql.connector
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

BLOCKED_WORDS = [
    "insert", "update", "delete", "drop", "alter",
    "create", "truncate", "grant", "revoke", "rename", "outfile",
]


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

def get_schema_with_values(max_values=25):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    tables = [row[0] for row in cursor.fetchall()]

    lines = []
    for table in tables:
        cursor.execute(f"DESCRIBE {table}")
        columns = cursor.fetchall()
        lines.append(f"Table {table}:")
        for col in columns:
            col_name, col_type = col[0], col[1]
            if isinstance(col_type, bytes):
                col_type = col_type.decode()
            note = ""
            if "text" in col_type.lower():
                cursor.execute(
                    f"SELECT DISTINCT `{col_name}` FROM {table} "
                    f"WHERE `{col_name}` IS NOT NULL LIMIT {max_values + 1}"
                )
                values = [str(r[0]) for r in cursor.fetchall()]
                if 0 < len(values) <= max_values:
                    note = " - possible values: " + ", ".join(f"'{v}'" for v in values)
            lines.append(f"  {col_name} ({col_type}){note}")

    cursor.close()
    conn.close()
    return "\n".join(lines)

def is_safe_select(sql):
    cleaned = sql.strip().rstrip(";").strip()
    lowered = cleaned.lower()
    if not (lowered.startswith("select") or lowered.startswith("with")):
        return False, "Only SELECT queries are allowed."
    if ";" in cleaned:
        return False, "Only one statement is allowed."
    for word in BLOCKED_WORDS:
        if re.search(rf"\b{word}\b", lowered):
            return False, f"Blocked keyword found: {word}"
    return True, ""


def run_query(sql):
    ok, reason = is_safe_select(sql)
    if not ok:
        raise ValueError(reason)

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(sql)
    rows = cursor.fetchall()
    columns = cursor.column_names
    cursor.close()
    conn.close()
    return pd.DataFrame(rows[:200], columns=columns)


if __name__ == "__main__":
    tests = [
        "SELECT winner FROM matches LIMIT 3",
        "DROP TABLE matches",
        "SELECT 1; DELETE FROM matches",
    ]
    for t in tests:
        print(t, "->", is_safe_select(t))