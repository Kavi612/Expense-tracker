import sqlite3

conn = sqlite3.connect("spendmate.db")
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE families ADD COLUMN code TEXT")
    conn.commit()
    print("✅ Column 'code' added successfully!")
except Exception as e:
    print("⚠️ Error:", e)

conn.close()

