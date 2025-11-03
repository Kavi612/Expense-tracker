import sqlite3
from datetime import datetime, timedelta

DB_PATH = "spendmate.db"

def create_demo_data():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # -------------------- FAMILY --------------------
    c.execute("""
        INSERT OR IGNORE INTO families (id, name)
        VALUES (1, 'Velmurugan Family')
    """)

    # -------------------- USERS --------------------
    users = [
        (1, 'father', 'pass123', 'Father'),
        (2, 'mother', 'pass123', 'Mother'),
        (3, 'son', 'pass123', 'Son'),
        (4, 'sister', 'pass123', 'Sister'),
    ]
    for u in users:
        c.execute("""
            INSERT OR IGNORE INTO users (id, username, password, display_name)
            VALUES (?, ?, ?, ?)
        """, u)

    # -------------------- FAMILY MEMBERS --------------------
    members = [(1, 1), (2, 1), (3, 1), (4, 1)]
    for m in members:
        c.execute("""
            INSERT OR IGNORE INTO family_members (user_id, family_id)
            VALUES (?, ?)
        """, m)

    # -------------------- EXPENSES --------------------
    now = datetime.now()
    expenses = [
        # Father
        (1, 1, 5000, 'Bills', 'Electricity bill', now - timedelta(days=3)),
        (1, 1, 2500, 'Groceries', 'Monthly shopping', now - timedelta(days=5)),
        (1, 1, 1200, 'Transport', 'Fuel', now - timedelta(days=1)),

        # Mother
        (2, 1, 2000, 'Food', 'Cooking essentials', now - timedelta(days=2)),
        (2, 1, 1500, 'Clothing', 'Festival saree', now - timedelta(days=8)),
        (2, 1, 700, 'Shopping', 'House decor', now - timedelta(days=4)),

        # Son
        (3, 1, 800, 'Snacks', 'Fast food with friends', now - timedelta(days=1)),
        (3, 1, 3000, 'Education', 'Books & stationery', now - timedelta(days=10)),
        (3, 1, 1500, 'Entertainment', 'Movie night', now - timedelta(days=6)),

        # Sister
        (4, 1, 900, 'Snacks', 'Ice cream & treats', now - timedelta(days=2)),
        (4, 1, 1200, 'Education', 'Tuition fees', now - timedelta(days=4)),
        (4, 1, 500, 'Shopping', 'Accessories', now - timedelta(days=3)),
    ]
    for e in expenses:
        c.execute("""
            INSERT INTO expenses (user_id, family_id, amount, category, note, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, e)

    # -------------------- GOALS --------------------
    goals = [
        (1, 1, 'Buy Washing Machine', 15000, 5000, '2025-12-31'),
        (2, 1, 'Family Vacation', 20000, 12000, '2025-11-20'),
        (3, 1, 'Buy Laptop', 60000, 25000, '2025-12-15'),
        (4, 1, 'Birthday Gift', 5000, 3000, '2025-11-10')
    ]
    for g in goals:
        c.execute("""
            INSERT OR IGNORE INTO goals (owner_user_id, family_id, title, target_amount, saved_amount, target_date)
            VALUES (?, ?, ?, ?, ?, ?)
        """, g)

    # -------------------- COINS (Gamified Rewards) --------------------
    coins = [
        (1, 150, 'Demo coins for father'),
        (2, 180, 'Demo coins for mother'),
        (3, 90, 'Demo coins for son'),
        (4, 110, 'Demo coins for sister')
    ]
    for c_data in coins:
        c.execute("""
            INSERT INTO coins (user_id, amount, reason, created_at)
            VALUES (?, ?, ?, ?)
        """, (c_data[0], c_data[1], c_data[2], datetime.now().isoformat()))

    conn.commit()
    conn.close()
    print("✅ Demo data created successfully for Velmurugan Family (4 members).")

if __name__ == "__main__":
    create_demo_data()
