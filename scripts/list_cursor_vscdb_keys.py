import sqlite3
from pathlib import Path

db = Path(r"C:\Users\shich\AppData\Roaming\Cursor\User\globalStorage\state.vscdb")
conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
cur = conn.cursor()
rows = cur.execute(
    """
    SELECT key, length(value)
    FROM ItemTable
    WHERE lower(key) LIKE '%cursor%'
       OR key LIKE 'storage.%'
       OR key LIKE 'telemetry.%'
    ORDER BY key
    """
).fetchall()
for key, length in rows:
    preview = cur.execute("SELECT substr(value,1,100) FROM ItemTable WHERE key=?", (key,)).fetchone()[0]
    print(f"{key}\t{length}\t{preview[:100]}")
conn.close()
