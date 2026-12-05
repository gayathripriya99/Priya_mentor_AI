import os
import re
import jwt
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError
from psycopg2 import IntegrityError
from dotenv import load_dotenv

from database.db import get_connection

load_dotenv(override=True)

router = APIRouter(prefix="/auth", tags=["Authentication"])
password_hasher = PasswordHasher()

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60 * 24

class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=128)

class LoginRequest(BaseModel):
    email: str
    password: str

def create_token(user):
    if not SECRET_KEY:
        raise HTTPException(500, "JWT_SECRET_KEY is not configured")

    now = datetime.now(timezone.utc)
    return jwt.encode(
        {
            "sub": str(user["id"]),
            "email": user["email"],
            "role": user["role"],
            "iat": now,
            "exp": now + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

def public_user(row):
    return {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": row["email"],
        "role": row["role"]
    }

def initialize_auth_table():
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(254) NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                role_id INTEGER NOT NULL REFERENCES roles(id),
                is_active BOOLEAN NOT NULL DEFAULT TRUE,
                created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    finally:
        cur.close()
        conn.close()

@router.post("/register", status_code=201)
def register(request: RegisterRequest):
    email = request.email.strip().lower()

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(400, "Enter a valid email address")

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            raise HTTPException(409, "This email is already registered")

        cur.execute("SELECT id FROM roles WHERE name = %s", ("user",))
        role = cur.fetchone()

        if not role:
            raise HTTPException(500, "Default user role is missing")

        hashed = password_hasher.hash(request.password)

        cur.execute("""
            INSERT INTO users (full_name, email, password_hash, role_id)
            VALUES (%s, %s, %s, %s)
            RETURNING id, full_name, email, role_id
        """, (request.full_name.strip(), email, hashed, role["id"]))

        created = cur.fetchone()
        conn.commit()

        user = {
            "id": created["id"],
            "full_name": created["full_name"],
            "email": created["email"],
            "role": "user"
        }

        return {
            "message": "Registration successful",
            "access_token": create_token(user),
            "token_type": "bearer",
            "user": user
        }

    except HTTPException:
        conn.rollback()
        raise
    except IntegrityError:
        conn.rollback()
        raise HTTPException(409, "This email is already registered")
    finally:
        cur.close()
        conn.close()

@router.post("/login")
def login(request: LoginRequest):
    email = request.email.strip().lower()

    conn = get_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
            SELECT u.id, u.full_name, u.email, u.password_hash,
                   u.is_active, r.name AS role
            FROM users u
            JOIN roles r ON r.id = u.role_id
            WHERE u.email = %s
        """, (email,))

        row = cur.fetchone()

        if not row:
            raise HTTPException(401, "Invalid email or password")

        if not row["is_active"]:
            raise HTTPException(403, "Account is disabled")

        try:
            password_hasher.verify(row["password_hash"], request.password)
        except (VerifyMismatchError, InvalidHashError):
            raise HTTPException(401, "Invalid email or password")

        user = public_user(row)

        return {
            "access_token": create_token(user),
            "token_type": "bearer",
            "user": user
        }
    finally:
        cur.close()
        conn.close()
