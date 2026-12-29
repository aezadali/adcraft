import hashlib
import hmac
import json
import os
import re
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt

from ..config import settings
from ..db.database import get_connection
from ..models.schemas import AuthResponse, LoginRequest, SignupRequest, UserResponse
from .security import sanitize_text

SESSION_TTL_DAYS = 7
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class AuthService:
    def _hash_password(self, password: str) -> str:
        """Hash a plaintext password using bcrypt with per-user salt."""
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")

    def _verify_password(self, password: str, stored_hash: str) -> tuple[bool, bool]:
        """Verify password against bcrypt or legacy PBKDF2 hash.

        Returns (is_valid, needs_rehash_to_bcrypt).
        """
        if not stored_hash:
            return False, False
        if stored_hash.startswith(("$2a$", "$2b$", "$2y$")):
            try:
                return bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")), False
            except Exception:
                return False, False
        try:
            salt, dk_hex = stored_hash.split(":", 1)
            candidate = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000).hex()
            return hmac.compare_digest(candidate, dk_hex), True
        except Exception:
            return False, False

    def _row_to_user(self, row) -> UserResponse:
        return UserResponse(
            id=row["id"],
            full_name=row["full_name"],
            email=row["email"],
            role=row["role"] or "Marketing Manager",
            avatar_url=row["avatar_url"] or "",
            created_at=row["created_at"],
        )

    def _ensure_tenant_defaults(self, user: UserResponse):
        """Ensure the user has isolated settings and brand_kit rows."""
        parts = user.full_name.strip().split(None, 1)
        first_name = parts[0] if parts else "User"
        last_name = parts[1] if len(parts) > 1 else ""
        now = datetime.utcnow().isoformat()
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM settings WHERE id = ?", (user.id,))
        if cursor.fetchone():
            cursor.execute(
                """
                UPDATE settings
                SET first_name = ?, last_name = ?, email = ?, role = ?, avatar_url = ?, updated_at = ?
                WHERE id = ?
                """,
                (first_name, last_name, user.email, user.role, user.avatar_url, now, user.id),
            )
        else:
            cursor.execute(
                """
                INSERT INTO settings (
                    id, first_name, last_name, email, role, avatar_url,
                    default_tone, default_language, default_format, default_template,
                    notify_product_updates, notify_generation_complete, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'Confident & modern', 'English (US)', '1080x1080', 'product_focus', 1, 1, ?)
                """,
                (user.id, first_name, last_name, user.email, user.role, user.avatar_url, now),
            )

        cursor.execute("SELECT id FROM brand_kit WHERE id = ?", (user.id,))
        if not cursor.fetchone():
            cursor.execute(
                """
                INSERT INTO brand_kit (id, brand_name, website, logo_url, colors, headline_font, body_font, default_cta, updated_at)
                VALUES (?, ?, '', '', ?, 'Inter Bold', 'Inter Regular', 'Shop Now', ?)
                """,
                (user.id, f"{first_name}'s Brand", json.dumps(["#17213D", "#F0FF6B", "#EEE9DE", "#5B5FEF"]), now),
            )

        conn.commit()
        conn.close()

    def _create_session(self, user: UserResponse) -> str:
        """Issue a signed HS256 JWT and persist its jti in sessions for revocation."""
        jti = secrets.token_hex(16)
        now = datetime.now(timezone.utc)
        expires = now + timedelta(days=SESSION_TTL_DAYS)

        payload = {
            "sub": user.id,
            "email": user.email,
            "role": user.role,
            "jti": jti,
            "iat": int(now.timestamp()),
            "exp": int(expires.timestamp()),
        }
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO sessions (token, user_id, created_at, expires_at)
            VALUES (?, ?, ?, ?)
            """,
            (jti, user.id, now.replace(tzinfo=None).isoformat(), expires.replace(tzinfo=None).isoformat()),
        )
        conn.commit()
        conn.close()
        return token

    def signup(self, payload: SignupRequest) -> AuthResponse:
        full_name = sanitize_text(payload.full_name, max_length=100)
        email = payload.email.strip().lower()
        role = sanitize_text(payload.role or "Marketing Manager", max_length=60) or "Marketing Manager"

        if len(full_name) < 2:
            raise ValueError("Please enter your full name (at least 2 characters).")
        if not EMAIL_RE.match(email):
            raise ValueError("Please enter a valid email address.")
        if len(payload.password) < 6:
            raise ValueError("Password must be at least 6 characters long.")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE LOWER(email) = ?", (email,))
        if cursor.fetchone():
            conn.close()
            raise FileExistsError("An account with this email already exists. Please log in.")

        user_id = f"usr_{uuid.uuid4().hex[:10]}"
        now = datetime.utcnow().isoformat()
        pw_hash = self._hash_password(payload.password)

        cursor.execute(
            """
            INSERT INTO users (id, full_name, email, password_hash, role, avatar_url, created_at)
            VALUES (?, ?, ?, ?, ?, '', ?)
            """,
            (user_id, full_name, email, pw_hash, role, now),
        )
        cursor.execute(
            """
            INSERT INTO notifications (id, user_id, type, title, message, read, link, created_at)
            VALUES (?, ?, 'system', 'Account Created', ?, 0, '/dashboard', ?)
            """,
            (str(uuid.uuid4()), user_id, f"Welcome to AdCraft AI, {full_name}!", now),
        )
        conn.commit()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()

        user = self._row_to_user(row)
        self._ensure_tenant_defaults(user)
        token = self._create_session(user)

        return AuthResponse(
            success=True,
            token=token,
            user=user,
            message=f"Account created for {user.full_name}",
        )

    def login(self, payload: LoginRequest) -> AuthResponse:
        email = payload.email.strip().lower()
        if not email or not payload.password:
            raise ValueError("Email and password are required.")

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE LOWER(email) = ?", (email,))
        row = cursor.fetchone()

        if not row:
            conn.close()
            raise PermissionError("Invalid email or password.")

        is_valid, needs_rehash = self._verify_password(payload.password, row["password_hash"])
        if not is_valid:
            conn.close()
            raise PermissionError("Invalid email or password.")

        if needs_rehash:
            new_hash = self._hash_password(payload.password)
            cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, row["id"]))
            conn.commit()

        conn.close()

        user = self._row_to_user(row)
        self._ensure_tenant_defaults(user)
        token = self._create_session(user)

        return AuthResponse(
            success=True,
            token=token,
            user=user,
            message=f"Welcome back, {user.full_name}!",
        )

    def _extract_session_key(self, clean_token: str) -> tuple[Optional[str], Optional[str]]:
        """Return (session_key, sub_user_id) from JWT or legacy opaque token."""
        if clean_token.count(".") == 2:
            try:
                decoded = jwt.decode(
                    clean_token,
                    settings.JWT_SECRET,
                    algorithms=[settings.JWT_ALGORITHM],
                )
                return decoded.get("jti"), decoded.get("sub")
            except jwt.PyJWTError:
                return None, None
        return clean_token, None

    def get_user_by_token(self, token: Optional[str]) -> Optional[UserResponse]:
        if not token or not token.strip():
            return None
        clean_token = token.strip()
        session_key, sub_user_id = self._extract_session_key(clean_token)
        if not session_key:
            return None

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT u.*, s.expires_at
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token = ?
            """,
            (session_key,),
        )
        row = cursor.fetchone()
        if not row:
            conn.close()
            return None

        if sub_user_id and row["id"] != sub_user_id:
            conn.close()
            return None

        try:
            expires_at = datetime.fromisoformat(row["expires_at"])
            if expires_at < datetime.utcnow():
                cursor.execute("DELETE FROM sessions WHERE token = ?", (session_key,))
                conn.commit()
                conn.close()
                return None
        except Exception:
            conn.close()
            return None

        user = self._row_to_user(row)
        conn.close()
        return user

    def logout(self, token: Optional[str]) -> bool:
        if not token or not token.strip():
            return False
        clean_token = token.strip()
        session_key = clean_token
        if clean_token.count(".") == 2:
            try:
                decoded = jwt.decode(
                    clean_token,
                    settings.JWT_SECRET,
                    algorithms=[settings.JWT_ALGORITHM],
                    options={"verify_exp": False},
                )
                session_key = decoded.get("jti") or clean_token
            except jwt.PyJWTError:
                return False

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM sessions WHERE token = ?", (session_key,))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted


auth_service = AuthService()
