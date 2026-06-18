"""百度通用文字识别（中文准确度高，接近商业扫字效果）。需在 Secrets 中配置密钥。"""
from __future__ import annotations

import base64
import json
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

_TOKEN_CACHE: dict[str, tuple[str, float]] = {}
_TOKEN_TTL = 25 * 24 * 3600  # 25 天


def _get_secrets() -> tuple[str, str] | None:
    try:
        import streamlit as st

        if not hasattr(st, "secrets"):
            return None
        key = str(st.secrets.get("baidu_ocr_api_key", "")).strip()
        secret = str(st.secrets.get("baidu_ocr_secret_key", "")).strip()
        if key and secret:
            return key, secret
    except Exception:
        pass
    return None


def baidu_ocr_configured() -> bool:
    return _get_secrets() is not None


def _fetch_json(url: str, data: dict | None = None, timeout: int = 30) -> dict:
    body = urlencode(data).encode() if data else None
    req = Request(url, data=body, method="POST" if data else "GET")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    with urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get_access_token(api_key: str, secret_key: str) -> str | None:
    import time

    cache_key = f"{api_key}:{secret_key}"
    cached = _TOKEN_CACHE.get(cache_key)
    if cached and time.time() < cached[1]:
        return cached[0]

    url = (
        "https://aip.baidubce.com/oauth/2.0/token?"
        f"grant_type=client_credentials&client_id={api_key}&client_secret={secret_key}"
    )
    try:
        data = _fetch_json(url)
    except (URLError, TimeoutError, json.JSONDecodeError):
        return None
    token = data.get("access_token")
    if token:
        _TOKEN_CACHE[cache_key] = (token, time.time() + _TOKEN_TTL)
    return token


def image_to_text_baidu(image_bytes: bytes) -> tuple[str, str | None]:
    creds = _get_secrets()
    if not creds:
        return "", "未配置百度云端识别"

    api_key, secret_key = creds
    token = _get_access_token(api_key, secret_key)
    if not token:
        return "", "百度云端识别无法获取访问令牌，请检查接口密钥配置"

    img_b64 = base64.b64encode(image_bytes).decode("utf-8")
    # accurate_basic：印刷体/拍照文字，中文效果更好
    api_url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/accurate_basic?access_token={token}"
    payload = {
        "image": img_b64,
        "language_type": "CHN_ENG",
        "detect_direction": "true",
    }

    try:
        data = _fetch_json(api_url, payload)
    except (URLError, TimeoutError) as exc:
        return "", f"百度云端识别网络错误：{exc}"
    except json.JSONDecodeError:
        return "", "百度云端识别返回数据异常"

    if "error_code" in data:
        return "", f"百度云端识别：{data.get('error_msg', data.get('error_code'))}"

    words = data.get("words_result") or []
    lines = [str(item.get("words", "")).strip() for item in words if item.get("words")]
    text = "\n".join(lines).strip()
    if not text:
        return "", None
    return text, None
