import hashlib
import hmac
import secrets
from .database import create_user, get_user

_ITERATIONS = 310_000

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"

def verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False

def register(username: str, password: str):
    username = username.strip()
    if len(username) < 3:
        return False, "Username must contain at least 3 characters."
    if len(username) > 30 or not username.replace("_", "").isalnum():
        return False, "Use only letters, numbers, and underscores (maximum 30 characters)."
    if len(password) < 8:
        return False, "Password must contain at least 8 characters."
    try:
        create_user(username, hash_password(password))
        return True, "Account created. You can now sign in."
    except Exception as exc:
        if "UNIQUE constraint failed" in str(exc):
            return False, "That username is already taken."
        return False, "Could not create the account. Please try again."

def login(username: str, password: str):
    user = get_user(username)
    if user and verify_password(password, user["password_hash"]):
        return {"id": user["id"], "username": user["username"]}
    return None
