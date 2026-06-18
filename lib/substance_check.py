"""配料文本与禁用物质名单匹配。"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, Literal
from urllib.request import urlopen

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "banned_substances.json"

SPECIAL_SUBSTANCE_XIANXINLIAO = "香辛料"
XIANGXINLIAO_NOTICE = (
    "若检测食品为薯片，泡面类，该物质不作为禁止使用物质；"
    "若检测食品为辣条、酱腌菜（如泡椒竹笋等），该食品慎用。"
)

FoodCategory = Literal["chips_noodles", "latiao_pickled"]

_CHIPS_NOODLES_KEYWORDS = (
    "薯片",
    "马铃薯片",
    "土豆片",
    "方便面",
    "泡面",
    "干脆面",
    "桶面",
    "杯面",
    "拉面",
    "即食面",
    "速食面",
    "速食面条",
)

_LATIAO_PICKLED_KEYWORDS = (
    "辣条",
    "酱腌菜",
    "腌菜",
    "泡椒",
    "竹笋",
    "泡菜",
    "榨菜",
    "咸菜",
    "酱菜",
    "山椒",
    "开味",
    "下饭菜",
    "酸笋",
)


@dataclass
class IngredientCheckResult:
    banned_matches: list[str] = field(default_factory=list)
    special_matches: list[str] = field(default_factory=list)
    food_category: FoodCategory | None = None
    should_warn: bool = False
    special_notes: list[str] = field(default_factory=list)


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\u3000", " ")
    text = re.sub(r"\s+", " ", text.strip())
    return text.lower()


def load_banned_from_file(path: Path | None = None) -> list[str]:
    path = path or DATA_FILE
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        data = json.load(f)
    items = data.get("substances", data) if isinstance(data, dict) else data
    return [str(x).strip() for x in items if str(x).strip()]


def load_banned_from_url(url: str) -> list[str]:
    with urlopen(url, timeout=15) as resp:
        raw = resp.read().decode("utf-8")
    data = json.loads(raw)
    items = data.get("substances", data) if isinstance(data, dict) else data
    return [str(x).strip() for x in items if str(x).strip()]


def save_banned_to_file(substances: Iterable[str], path: Path | None = None) -> None:
    path = path or DATA_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    unique = []
    seen = set()
    for s in substances:
        s = str(s).strip()
        if not s:
            continue
        key = s.lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(s)
    payload = {"substances": unique, "updated_at": __import__("datetime").date.today().isoformat()}
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)


def find_matches(ingredient_text: str, banned_list: list[str]) -> list[str]:
    if not ingredient_text or not banned_list:
        return []
    normalized_ingredients = normalize_text(ingredient_text)
    raw_ingredients = ingredient_text
    matches: list[str] = []
    for substance in banned_list:
        s = substance.strip()
        if not s:
            continue
        if s == SPECIAL_SUBSTANCE_XIANXINLIAO:
            continue
        if s.lower() in normalized_ingredients or s in raw_ingredients:
            matches.append(s)
    return matches


def contains_xiangxinliao(ingredient_text: str) -> bool:
    if not ingredient_text:
        return False
    return SPECIAL_SUBSTANCE_XIANXINLIAO in ingredient_text


def detect_food_category(ingredient_text: str) -> FoodCategory | None:
    if not ingredient_text:
        return None
    text = ingredient_text
    if any(kw in text for kw in _LATIAO_PICKLED_KEYWORDS):
        return "latiao_pickled"
    if any(kw in text for kw in _CHIPS_NOODLES_KEYWORDS):
        return "chips_noodles"
    return None


def analyze_ingredients(ingredient_text: str, banned_list: list[str]) -> IngredientCheckResult:
    result = IngredientCheckResult()
    if not ingredient_text.strip():
        return result

    result.banned_matches = find_matches(ingredient_text, banned_list)
    result.food_category = detect_food_category(ingredient_text)

    if contains_xiangxinliao(ingredient_text):
        result.special_matches.append(SPECIAL_SUBSTANCE_XIANXINLIAO)
        result.special_notes.append(XIANGXINLIAO_NOTICE)

    has_xiangxinliao = bool(result.special_matches)
    xiangxinliao_warns = has_xiangxinliao and result.food_category == "latiao_pickled"
    result.should_warn = bool(result.banned_matches) or xiangxinliao_warns
    return result
