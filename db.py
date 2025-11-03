import sqlite3
from datetime import datetime

DB_PATH = "spendmate.db"


# -------------------- DATABASE CONNECTION --------------------
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


# -------------------- INITIALIZE DATABASE --------------------
def init_db():
    conn = get_conn()
    cur = conn.cursor()

    # Users
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT,
        display_name TEXT,
        language TEXT
    )
    """)

    
    # ✅ families (now with code)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS families (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        code TEXT UNIQUE
    )
    """)
    # Family Members
    cur.execute("""
    CREATE TABLE IF NOT EXISTS family_members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        family_id INTEGER,
        user_id INTEGER,
        role TEXT,
        FOREIGN KEY(family_id) REFERENCES families(id),
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    # Expenses
    cur.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        family_id INTEGER,
        amount REAL,
        category TEXT,
        note TEXT,
        created_at TEXT,
        source TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(family_id) REFERENCES families(id)
    )
    """)

    # Goals
    cur.execute("""
    CREATE TABLE IF NOT EXISTS goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        owner_user_id INTEGER,
        family_id INTEGER,
        title TEXT,
        target_amount REAL,
        saved_amount REAL DEFAULT 0,
        target_date TEXT,
        created_at TEXT,
        FOREIGN KEY(owner_user_id) REFERENCES users(id),
        FOREIGN KEY(family_id) REFERENCES families(id)
    )
    """)

    # Coins (Gamified Rewards)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS coins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount INTEGER,
        reason TEXT,
        created_at TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id)
    )
    """)

    conn.commit()
    conn.close()


# -------------------- USER FUNCTIONS --------------------
def register_user(username, password, display_name=""):
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (username, password, display_name) VALUES (?, ?, ?)",
            (username, password, display_name)
        )
        conn.commit()
        uid = cur.lastrowid
        conn.close()
        return True, uid
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Username already exists. Please choose another."
    except Exception as e:
        conn.close()
        return False, str(e)



def verify_user(username, password):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, username, display_name FROM users
        WHERE username=? AND password=?
    """, (username, password))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


# -------------------- FAMILY FUNCTIONS --------------------
import random
import string

def generate_family_code():
    return "FAM-" + ''.join(random.choices(string.digits, k=5))

def create_family(name):
    conn = get_conn()
    cur = conn.cursor()
    code = generate_family_code()
    cur.execute("INSERT INTO families (name, code) VALUES (?, ?)", (name, code))
    conn.commit()
    fid = cur.lastrowid
    conn.close()
    return fid, code  # return both id and code




def add_member_to_family(family_id, user_id, role="member"):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO family_members (family_id, user_id, role)
        VALUES (?, ?, ?)
    """, (family_id, user_id, role))
    conn.commit()
    conn.close()


def get_family_for_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT f.* FROM families f
        JOIN family_members fm ON fm.family_id = f.id
        WHERE fm.user_id = ?
    """, (user_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# -------------------- EXPENSE FUNCTIONS --------------------
def add_expense(user_id, amount, category, note="", family_id=None, source="manual"):
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute("""
        INSERT INTO expenses (user_id, family_id, amount, category, note, created_at, source)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (user_id, family_id, float(amount), category, note, now, source))
    conn.commit()
    conn.close()


def get_expenses_for_user(user_id, limit=100):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM expenses WHERE user_id=? ORDER BY created_at DESC LIMIT ?
    """, (user_id, limit))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_expenses_for_family(family_id, limit=500):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT * FROM expenses WHERE family_id=? ORDER BY created_at DESC LIMIT ?
    """, (family_id, limit))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_summary_for_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT IFNULL(SUM(amount),0) as total FROM expenses WHERE user_id=?", (user_id,))
    total = cur.fetchone()["total"] or 0
    cur.execute("SELECT category, IFNULL(SUM(amount),0) as cat_sum FROM expenses WHERE user_id=? GROUP BY category", (user_id,))
    cats = {r["category"]: r["cat_sum"] for r in cur.fetchall()}
    conn.close()
    return {"total": total, "by_category": cats}


def get_summary_for_family(family_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT IFNULL(SUM(amount),0) as total FROM expenses WHERE family_id=?", (family_id,))
    total = cur.fetchone()["total"] or 0
    cur.execute("SELECT category, IFNULL(SUM(amount),0) as cat_sum FROM expenses WHERE family_id=? GROUP BY category", (family_id,))
    cats = {r["category"]: r["cat_sum"] for r in cur.fetchall()}
    conn.close()
    return {"total": total, "by_category": cats}
def get_family_for_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT f.id, f.name, f.code FROM families f
    JOIN family_members fm ON fm.family_id = f.id
    WHERE fm.user_id = ?
    """, (user_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# -------------------- GOAL FUNCTIONS --------------------
def create_goal(owner_user_id, title, target_amount, target_date, family_id=None):
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute("""
        INSERT INTO goals (owner_user_id, family_id, title, target_amount, target_date, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (owner_user_id, family_id, title, target_amount, target_date, now))
    conn.commit()
    conn.close()


def list_goals_for_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM goals WHERE owner_user_id=? ORDER BY created_at DESC", (user_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


# -------------------- COIN / GAMIFICATION --------------------
def add_coins(user_id, amount, reason=""):
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute("""
        INSERT INTO coins (user_id, amount, reason, created_at)
        VALUES (?, ?, ?, ?)
    """, (user_id, amount, reason, now))
    conn.commit()
    conn.close()


def get_coins_for_user(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT SUM(amount) as total FROM coins WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    total = row["total"] or 0
    conn.close()
    return total
import random
import string

def generate_family_code():
    """Generate a unique family code like FAM-12345"""
    return "FAM-" + ''.join(random.choices(string.digits, k=5))

