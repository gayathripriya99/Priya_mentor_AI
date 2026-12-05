import getpass
import re

from argon2 import PasswordHasher
from database.db import get_connection

print("===== PRIYA MENTOR AI - ADMIN SETUP =====")

full_name = input("Admin full name: ").strip()
email = input("Admin email: ").strip().lower()

if not full_name:
    raise SystemExit("Name cannot be empty.")

if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
    raise SystemExit("Enter a valid email address.")

password = getpass.getpass("Admin password (hidden): ")
confirm_password = getpass.getpass("Confirm password (hidden): ")

if len(password) < 12:
    raise SystemExit("Password must contain at least 12 characters.")

if password != confirm_password:
    raise SystemExit("Passwords do not match.")

password_hash = PasswordHasher().hash(password)

conn = get_connection()

try:
    cur = conn.cursor()

    cur.execute(
        "SELECT id FROM roles WHERE name = %s",
        ("admin",)
    )
    admin_role = cur.fetchone()

    if not admin_role:
        raise SystemExit("Admin role does not exist.")

    cur.execute(
        "SELECT id FROM users WHERE email = %s",
        (email,)
    )
    if cur.fetchone():
        raise SystemExit("This email is already registered.")

    cur.execute(
        "SELECT COUNT(*) AS total FROM users WHERE role_id = %s",
        (admin_role["id"],)
    )

    if cur.fetchone()["total"] > 0:
        raise SystemExit("An admin account already exists.")

    cur.execute("""
        INSERT INTO users (full_name, email, password_hash, role_id)
        VALUES (%s, %s, %s, %s)
        RETURNING id, full_name, email
    """, (full_name, email, password_hash, admin_role["id"]))

    admin = cur.fetchone()
    conn.commit()

    print("\nAdmin account created successfully.")
    print("Admin ID:", admin["id"])
    print("Admin name:", admin["full_name"])
    print("Admin email:", admin["email"])

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
