"""配料表 OCR：优先百度云端 / CnOCR 中文模型，避免误用英文 Tesseract 结果。"""
from __future__ import annotations

import io
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageOps

from lib.baidu_ocr import baidu_ocr_configured, image_to_text_baidu

WINDOWS_TESSERACT_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    r"D:\Program Files\Tesseract-OCR\tesseract.exe",
    r"D:\Tesseract-OCR\tesseract.exe",
]

_rapid_ocr_engine = None
_last_engine_used = ""

# 配料表拍照：PP-OCR 检测 + 场景识别（naive_det 只适合单行，易漏检整页）
_CN_OCR_LABEL = "CnOcr（中文）"
_CN_OCR_DET = "ch_PP-OCRv5_det"
_CN_OCR_REC = "scene-densenet_lite_136-gru"
_CN_OCR_MIN_LINE_SCORE = 0.35

_cnocr_engine = None

_CHINESE_RE = re.compile(r"[\u4e00-\u9fff]")


def last_ocr_engine() -> str:
    return _last_engine_used or "未知"


def _set_engine(name: str) -> None:
    global _last_engine_used
    _last_engine_used = name


def _resolve_tesseract_cmd() -> str | None:
    found = shutil.which("tesseract")
    if found:
        return found
    if sys.platform == "win32":
        for path in WINDOWS_TESSERACT_PATHS:
            if Path(path).is_file():
                return path
    return None


def configure_tesseract() -> str | None:
    cmd = _resolve_tesseract_cmd()
    if not cmd:
        return None
    try:
        import pytesseract

        pytesseract.pytesseract.tesseract_cmd = cmd
    except ImportError:
        pass
    return cmd


def tesseract_has_chinese() -> bool:
    cmd = configure_tesseract()
    if not cmd:
        return False
    try:
        proc = subprocess.run(
            [cmd, "--list-langs"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return "chi_sim" in (proc.stdout or "") + (proc.stderr or "")
    except (OSError, subprocess.TimeoutExpired):
        return False


def cnocr_available() -> bool:
    try:
        import cnocr  # noqa: F401

        return True
    except ImportError:
        return False


def rapidocr_available() -> bool:
    try:
        import rapidocr_onnxruntime  # noqa: F401

        return True
    except ImportError:
        return False


def tesseract_available() -> bool:
    return configure_tesseract() is not None and tesseract_has_chinese()


def ocr_available() -> bool:
    return (
        baidu_ocr_configured()
        or cnocr_available()
        or rapidocr_available()
        or (_tesseract_enabled() and tesseract_available())
    )


def ocr_status_label() -> str:
    if baidu_ocr_configured():
        return "百度云端识别（已配置）"
    if cnocr_available():
        return _CN_OCR_LABEL
    if rapidocr_available():
        return "快速文字识别"
    if tesseract_available():
        return "本地识别（仅中文）"
    return "未就绪"


def chinese_char_count(text: str) -> int:
    return len(_CHINESE_RE.findall(text))


def is_plausible_chinese_ingredient_text(text: str) -> bool:
    """配料表识别结果应含一定量汉字，避免采纳 Tesseract 英文乱码。"""
    if not text or not text.strip():
        return False
    compact = re.sub(r"\s+", "", text)
    if not compact:
        return False
    cn = chinese_char_count(compact)
    latin = len(re.findall(r"[A-Za-z]", compact))
    ratio = cn / len(compact)
    if len(compact) > 8 and ratio < 0.12 and latin > cn:
        return False
    # 配料表通常较长；单字/符号误判（如 CnOCR 只认出 1 个字符）直接丢弃
    if len(compact) > 10 and cn < 4:
        return False
    if cn >= 4:
        return True
    if cn >= 2 and len(compact) >= 8 and ratio >= 0.2:
        return True
    # 极短手动输入：如「水」「食盐」
    if cn >= 1 and len(compact) <= 8:
        return True
    return False


def ocr_quality_score(text: str) -> float:
    """用于多引擎结果择优：汉字数量、占比、文本长度。"""
    if not is_plausible_chinese_ingredient_text(text):
        return 0.0
    compact = re.sub(r"\s+", "", text)
    cn = chinese_char_count(compact)
    ratio = cn / len(compact)
    length_factor = min(len(compact) / 50.0, 2.5)
    latin = len(re.findall(r"[A-Za-z]", compact))
    latin_penalty = 0.6 if latin > cn * 2 and len(compact) > 20 else 1.0
    return cn * (ratio**0.5) * length_factor * latin_penalty


def _tesseract_enabled() -> bool:
    """Tesseract 中文效果差，默认关闭；仅本地显式开启时使用。"""
    flag = os.environ.get("ENABLE_TESSERACT_OCR", "").strip().lower()
    return flag in ("1", "true", "yes")


def _load_image(image_bytes: bytes) -> Image.Image:
    img = Image.open(io.BytesIO(image_bytes))
    img = ImageOps.exif_transpose(img)
    return img.convert("RGB")


def _preprocess_image(img: Image.Image) -> np.ndarray:
    """适度增强；过重锐化/对比度会降低手机拍照识别率。"""
    w, h = img.size
    min_side = min(w, h)
    if min_side < 1200:
        scale = min(1200 / min_side, 2.0)
        img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Sharpness(img).enhance(1.05)
    return np.array(img)


def _get_cnocr():
    global _cnocr_engine
    if _cnocr_engine is None:
        from cnocr import CnOcr

        _cnocr_engine = CnOcr(
            det_model_name=_CN_OCR_DET,
            rec_model_name=_CN_OCR_REC,
            rec_model_backend="onnx",
            det_model_backend="onnx",
        )
    return _cnocr_engine


def _load_cnocr() -> None:
    _get_cnocr()


def warm_ocr_models() -> None:
    """预加载 CnOCR 模型（在用户首次识别时调用，不在打开页面时阻塞）。"""
    if not cnocr_available():
        return
    try:
        import streamlit as st

        @st.cache_resource(show_spinner=False)
        def _cached_cnocr_v2():
            _load_cnocr()
            return True

        _cached_cnocr_v2()
    except Exception:
        _load_cnocr()


def _get_rapid_ocr():
    global _rapid_ocr_engine
    if _rapid_ocr_engine is None:
        from rapidocr_onnxruntime import RapidOCR

        _rapid_ocr_engine = RapidOCR()
    return _rapid_ocr_engine


def _lines_from_cnocr_output(
    out,
    *,
    min_score: float = _CN_OCR_MIN_LINE_SCORE,
) -> list[str]:
    """兼容 CnOCR 2.x（dict 含 text/position）与旧版输出格式。"""
    if not out:
        return []

    ordered: list[tuple[float, float, str]] = []
    plain: list[str] = []

    for idx, item in enumerate(out):
        if isinstance(item, dict):
            line_score = item.get("score")
            if line_score is not None:
                try:
                    if float(line_score) < min_score:
                        continue
                except (TypeError, ValueError):
                    pass
            raw = item.get("text", item.get("chars", ""))
            if isinstance(raw, str):
                s = raw.strip()
            elif raw is not None:
                s = "".join(str(x) for x in raw).strip()
            else:
                s = ""
            if not s:
                continue
            pos = item.get("position")
            if pos is not None:
                try:
                    arr = np.asarray(pos, dtype=float)
                    y = float(arr[:, 1].mean())
                    x = float(arr[:, 0].mean())
                    ordered.append((y, x, s))
                    continue
                except (TypeError, ValueError, IndexError):
                    pass
            plain.append(s)
        elif isinstance(item, str):
            s = item.strip()
            if s:
                plain.append(s)
        elif isinstance(item, (list, tuple)):
            joined = "".join(str(x) for x in item if x).strip()
            if joined:
                plain.append(joined)

    if ordered:
        ordered.sort(key=lambda t: (t[0], t[1]))
        return [t[2] for t in ordered]
    return plain


def _ocr_baidu(image_bytes: bytes) -> tuple[str, str | None, str]:
    text, err = image_to_text_baidu(image_bytes)
    return text, err, "百度云端识别"


def _ocr_cnocr(img: Image.Image) -> tuple[str, str | None, str]:
    try:
        arr = _preprocess_image(img)
        out = _get_cnocr().ocr(arr)
        text = "\n".join(_lines_from_cnocr_output(out)).strip()
        if text:
            return text, None, _CN_OCR_LABEL
        return "", "未识别到中文", _CN_OCR_LABEL
    except Exception as exc:
        return "", f"{_CN_OCR_LABEL}：{exc}", _CN_OCR_LABEL


def _ocr_rapid(img: Image.Image) -> tuple[str, str | None, str]:
    try:
        arr = _preprocess_image(img)
        result, _ = _get_rapid_ocr()(arr)
        if not result:
            return "", None, "快速文字识别"
        lines: list[str] = []
        for item in result:
            if len(item) >= 2 and item[1]:
                line = str(item[1]).strip()
                if line:
                    lines.append(line)
        return "\n".join(lines).strip(), None, "快速文字识别"
    except Exception as exc:
        return "", f"快速文字识别：{exc}", "快速文字识别"


def _ocr_tesseract_chinese_only(img: Image.Image) -> tuple[str, str | None, str]:
    if not tesseract_has_chinese():
        return "", "本地识别未安装简体中文语言包", "本地识别（仅中文）"

    try:
        import pytesseract
    except ImportError:
        return "", "未安装本地识别组件", "本地识别（仅中文）"

    cmd = configure_tesseract()
    if not cmd:
        return "", "未找到本地识别程序", "本地识别（仅中文）"

    tess_dir = str(Path(cmd).parent)
    if sys.platform == "win32" and tess_dir not in os.environ.get("PATH", ""):
        os.environ["PATH"] = tess_dir + os.pathsep + os.environ.get("PATH", "")

    try:
        arr = _preprocess_image(img)
        pil = Image.fromarray(arr)
        # 仅简体中文，避免误识别为英文
        text = pytesseract.image_to_string(pil, lang="chi_sim")
        return text.strip(), None, "本地识别（仅中文）"
    except Exception as exc:
        return "", f"本地识别：{exc}", "本地识别（仅中文）"


def _collect_engine_result(
    text: str,
    err: str | None,
    engine: str,
    errors: list[str],
    candidates: list[tuple[str, str, float]],
) -> None:
    if err:
        errors.append(err)
    if not text or not text.strip():
        return
    score = ocr_quality_score(text)
    if score > 0:
        candidates.append((text.strip(), engine, score))


def _pick_best_ocr(candidates: list[tuple[str, str, float]]) -> tuple[str, str] | None:
    if not candidates:
        return None
    text, engine, _ = max(candidates, key=lambda item: item[2])
    _set_engine(engine)
    return text, engine


def image_to_text(image_bytes: bytes) -> tuple[str, str | None]:
    """
    返回 (识别文本, 错误信息)。
    多引擎并行尝试后择优（百度 / CnOcr / RapidOCR），避免误用劣质单条结果。
    """
    try:
        img = _load_image(image_bytes)
    except Exception as exc:
        return "", f"无法读取图片：{exc}"

    if not ocr_available():
        return (
            "",
            "未安装中文文字识别。请执行 pip install -r requirements.txt；"
            "或配置百度云端识别，见 docs/配置百度OCR.md。",
        )

    errors: list[str] = []
    candidates: list[tuple[str, str, float]] = []

    if baidu_ocr_configured():
        _collect_engine_result(*_ocr_baidu(image_bytes), errors, candidates)

    if cnocr_available():
        _collect_engine_result(*_ocr_cnocr(img), errors, candidates)

    if rapidocr_available():
        _collect_engine_result(*_ocr_rapid(img), errors, candidates)

    if _tesseract_enabled() and tesseract_available():
        _collect_engine_result(
            *_ocr_tesseract_chinese_only(img),
            errors,
            candidates,
        )

    picked = _pick_best_ocr(candidates)
    if picked:
        return picked[0], None

    hint = (
        "未能识别出中文配料表文字。\n\n"
        "建议：① 确认页面底部显示「CnOcr（中文）」或「快速文字识别」；"
        "② 重新执行 pip install -r requirements.txt 后重启应用；"
        "③ 换更清晰、正对配料表的照片；④ 见 docs/免费中文识别说明.md。"
    )
    if errors:
        hint += f"\n\n技术信息：{'；'.join(errors[:3])}"
    return "", hint

