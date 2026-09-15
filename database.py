import sqlite3

def create_table():
    conn = sqlite3.connect("complaints.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS complaints(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tracking_id TEXT,
        complaint TEXT,
        sector TEXT,
        priority TEXT,
        department TEXT,
        status TEXT DEFAULT 'Pending'
    )
    """)

    conn.commit()
    conn.close()


def insert_complaint(tracking_id, complaint, sector, priority, department, status="Pending"):
    conn = sqlite3.connect("complaints.db")
    c = conn.cursor()

    c.execute(
        "INSERT INTO complaints (tracking_id, complaint, sector, priority, department, status) VALUES (?,?,?,?,?,?)",
        (tracking_id, complaint, sector, priority, department, status)
    )

    conn.commit()
    conn.close()


def update_status(tracking_id, new_status):
    conn = sqlite3.connect("complaints.db")
    c = conn.cursor()

    c.execute(
        "UPDATE complaints SET status = ? WHERE tracking_id = ?",
        (new_status, tracking_id)
    )

    conn.commit()
    conn.close()


def view_complaints():
    conn = sqlite3.connect("complaints.db")
    c = conn.cursor()

    c.execute("SELECT * FROM complaints")

    data = c.fetchall()

    conn.close()

    return data