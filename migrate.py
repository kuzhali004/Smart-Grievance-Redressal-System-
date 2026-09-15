import sqlite3

conn = sqlite3.connect("complaints.db")
conn.execute("ALTER TABLE complaints ADD COLUMN status TEXT DEFAULT 'Pending'")
conn.commit()
conn.close()
print("done")