"""User authentication utilities with bcrypt password hashing."""

import re
from typing import Optional

import bcrypt
import streamlit as st

from utils.database import create_user, get_user_by_email, get_user_by_username


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def validate_email(email: str) -> bool:
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, str]:
    if len(password) < 6:
        return False, "Password must be at least 6 characters."
    return True, ""


def register_user(username: str, email: str, password: str) -> tuple[bool, str]:
    username = username.strip()
    email = email.strip().lower()

    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if not validate_email(email):
        return False, "Invalid email address."
    valid, msg = validate_password(password)
    if not valid:
        return False, msg
    if get_user_by_username(username):
        return False, "Username already exists."
    if get_user_by_email(email):
        return False, "Email already registered."

    user_id = create_user(username, email, hash_password(password))
    if user_id is None:
        return False, "Registration failed. Please try again."
    return True, "Registration successful! Please log in."


def login_user(username: str, password: str) -> tuple[bool, str, Optional[dict]]:
    user = get_user_by_username(username.strip())
    if not user:
        return False, "Invalid username or password.", None
    if not verify_password(password, user["password_hash"]):
        return False, "Invalid username or password.", None
    return True, "Login successful!", user


def init_session_state() -> None:
    defaults = {
        "authenticated": False,
        "user": None,
        "user_id": None,
        "username": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def login_session(user: dict) -> None:
    st.session_state.authenticated = True
    st.session_state.user = user
    st.session_state.user_id = user["id"]
    st.session_state.username = user["username"]


def logout_session() -> None:
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.user_id = None
    st.session_state.username = None


def require_auth() -> bool:
    """Return True if user is authenticated."""
    init_session_state()
    return st.session_state.authenticated
