"""Lightweight local authentication backed by SQLite."""

import base64
import hashlib
import hmac
import secrets
import sqlite3
from pathlib import Path
from typing import Dict, Optional, Tuple


class AuthStore:
    """Persist demo users locally without requiring a separate database server."""

    def __init__(self, db_path: Path):
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _ensure_schema(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    full_name TEXT,
                    password_salt TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.commit()

    def _normalize_username(self, username: str) -> str:
        return " ".join(str(username).strip().split()).lower()

    def _clean_name(self, value: str) -> str:
        return " ".join(str(value).strip().split())

    def _hash_password(self, password: str, salt: bytes) -> str:
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            200000,
        )
        return base64.b64encode(digest).decode("ascii")

    def create_user(
        self,
        username: str,
        password: str,
        full_name: str = "",
    ) -> Tuple[bool, str, Optional[Dict[str, str]]]:
        normalized_username = self._normalize_username(username)
        display_name = self._clean_name(full_name)

        if len(normalized_username) < 3:
            return False, "Username must be at least 3 characters.", None
        if len(password) < 6:
            return False, "Password must be at least 6 characters.", None

        with self._connect() as connection:
            existing = connection.execute(
                "SELECT username FROM users WHERE username = ?",
                (normalized_username,),
            ).fetchone()
            if existing is not None:
                return False, "That username already exists. Please log in instead.", None

            salt = secrets.token_bytes(16)
            connection.execute(
                """
                INSERT INTO users (username, full_name, password_salt, password_hash)
                VALUES (?, ?, ?, ?)
                """,
                (
                    normalized_username,
                    display_name,
                    base64.b64encode(salt).decode("ascii"),
                    self._hash_password(password, salt),
                ),
            )
            connection.commit()

        user = {
            "username": normalized_username,
            "full_name": display_name,
        }
        return True, "Account created successfully.", user

    def authenticate_user(
        self,
        username: str,
        password: str,
    ) -> Tuple[bool, str, Optional[Dict[str, str]]]:
        normalized_username = self._normalize_username(username)
        if not normalized_username or not password:
            return False, "Enter both username and password.", None

        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT username, full_name, password_salt, password_hash
                FROM users
                WHERE username = ?
                """,
                (normalized_username,),
            ).fetchone()

        if row is None:
            return False, "Account not found. Please sign up first.", None

        salt = base64.b64decode(row["password_salt"])
        candidate_hash = self._hash_password(password, salt)
        if not hmac.compare_digest(candidate_hash, row["password_hash"]):
            return False, "Incorrect password.", None

        user = {
            "username": row["username"],
            "full_name": row["full_name"] or "",
        }
        welcome_name = user["full_name"] or user["username"]
        return True, f"Welcome back, {welcome_name}.", user
