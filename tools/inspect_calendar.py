import sqlite3
con = sqlite3.connect('data/raw/calendar.db')
for table in ['entry','target']:
    print('---', table)
    print(con.execute(f"pragma table_info({table})").fetchall())
    for row in con.execute(f"select * from {table} limit 2"):
        print(row)
