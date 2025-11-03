import sqlite3

DB_PATH = "spendmate.db"

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

print("🔍 Existing tables in your DB:\n")
for row in c.execute("SELECT name FROM sqlite_master WHERE type='table';"):
    print("-", row[0])

print("\n📋 Users table schema:\n")
for row in c.execute("PRAGMA table_info(users);"):
    print(row)

conn.close()

