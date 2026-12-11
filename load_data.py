import os
from urllib.parse import quote_plus

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

user = os.getenv("ADMIN_USER")
password = quote_plus(os.getenv("ADMIN_PASSWORD"))
db = os.getenv("DB_NAME")

engine = create_engine(f"mysql+pymysql://{user}:{password}@localhost/{db}")

for name in ["matches", "deliveries"]:
    df = pd.read_csv(f"data/{name}.csv")
    if "over" in df.columns:
        df = df.rename(columns={"over": "over_number"})
    print(f"\n{name}: {df.shape[0]} rows, {df.shape[1]} columns")
    print("Columns:", list(df.columns))
    df.to_sql(name, engine, if_exists="replace", index=False, chunksize=5000)
    print(f"Loaded table: {name}")