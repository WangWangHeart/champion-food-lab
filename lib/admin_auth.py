"""管理后台密码读写。"""
from __future__ import annotations

import json
from pathlib import Path

CONFIG_FILE = Path(__file__).resolve().parent.parent / "data" / "admin_config.json"
DEFAULT_PASSWORD = "37418035"


def load_admin_password() -> str:
    if CONFIG_FILE.exists():
        try:
            with CONFIG_FILE.open(encoding="utf-8") as f:
                data = json.load(f)
            pwd = str(data.get("admin_password", "")).strip()
            if pwd:
                return pwd
        except (json.JSONDecodeError, OSError):
            pass
    return DEFAULT_PASSWORD


def save_admin_password(new_password: str) -> None:
    new_password = new_password.strip()
    if not new_password:
        raise ValueError("密码不能为空")
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump({"admin_password": new_password}, f, ensure_ascii=False, indent=2)


def get_effective_admin_password() -> str:
    """优先使用本地配置文件（后台改密后立即生效）。"""
    if CONFIG_FILE.exists():
        return load_admin_password()
    try:
        import streamlit as st

        if hasattr(st, "secrets") and "admin_password" in st.secrets:
            return str(st.secrets["admin_password"]).strip()
    except Exception:
        pass
    return DEFAULT_PASSWORD


def verify_password(password: str) -> bool:
    return password == get_effective_admin_password()
