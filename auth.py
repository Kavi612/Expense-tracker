import sqlite3
import hashlib
from db import create_family, add_member_to_family, get_family_for_user, verify_user, register_user

DB_PATH = "spendmate.db"  # ✅ same as your db.py path


# ------------------ User Table ------------------
def create_user_table():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            display_name TEXT,
            language TEXT
        )
    """)
    conn.commit()
    conn.close()


# ------------------ Helpers ------------------
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ------------------ Registration with Family ------------------
def register_with_family(username, password, display_name, family_action, family_name_or_id):
    success, user_or_err = register_user(username, password, display_name)
    if not success:
        return False, user_or_err

    user_id = user_or_err
    if family_action == "create":
        fid, family_code = create_family(family_name_or_id)
        add_member_to_family(fid, user_id, "admin")
        return True, f"Family created successfully! ✅ Your Family Code is: {family_code}"
    elif family_action == "join":
        try:
            fid = int(family_name_or_id)
            add_member_to_family(fid, user_id, "member")
            return True, f"Joined existing family successfully! 🏠"
        except Exception:
            return False, "Invalid family ID. Please check again."

    return True, user_id



# ------------------ Login ------------------
def login_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        SELECT id, username, display_name, language 
        FROM users WHERE username=? AND password=?
    """, (username, hash_password(password)))
    data = c.fetchone()
    conn.close()
    return data


# ------------------ Family-Aware Verification ------------------
from db import verify_user, get_family_for_user

def verify_user_with_family(username, password, family_code):
    user = verify_user(username, password)
    if not user:
        return None  # invalid credentials

    families = get_family_for_user(user["id"])
    for f in families:
        if f["code"].strip().lower() == family_code.strip().lower():  # ✅ match by code
            user["family_id"] = f["id"]
            user["family_name"] = f["name"]
            user["family_code"] = f["code"]
            return user
    return None



