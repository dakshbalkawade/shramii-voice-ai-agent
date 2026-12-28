import os
from pathlib import Path
from dotenv import load_dotenv
import psycopg
load_dotenv()
dsn=os.getenv("POSTGRES_DSN")
if not dsn: raise SystemExit("Set POSTGRES_DSN in .env")
sql=(Path(__file__).resolve().parents[1]/"sql"/"schema.sql").read_text(encoding="utf-8")
with psycopg.connect(dsn) as conn:
    conn.execute(sql)
print("PostgreSQL schema created.")
