import sqlite3
conn = sqlite3.connect('controllership_central.db')
tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
for t in tables:
    name = t[0]
    count = conn.execute(f"SELECT COUNT(*) FROM [{name}]").fetchone()[0]
    if count > 0:
        print(f"{name}: {count}")
conn.close()
