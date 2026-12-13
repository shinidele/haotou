import sqlite3
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "data/raw/calendar.db"
conn = sqlite3.connect(path)
tables = [row[0] for row in conn.execute("select name from sqlite_master where type='table'")]
print("TABLES:", tables)
for table in tables:
    count = conn.execute(f"select count(*) from {table}").fetchone()[0]
    print(f"\n== {table} ({count}) ==")
    cols = [row[1] for row in conn.execute(f"pragma table_info({table})")]
    print("COLUMNS:", cols)
    for row in conn.execute(f"select * from {table} limit 3"):
        print(dict(zip(cols, row)))
