"""
冠军实验室—运动员食品风险助手
运动员：拍照/上传配料表或粘贴文字，检测是否含禁用物质。
工作人员：侧边栏管理后台维护禁用物质名单。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from lib.admin_auth import save_admin_password, verify_password
from lib.baidu_ocr import baidu_ocr_configured
from lib.ocr import image_to_text, last_ocr_engine, ocr_available, ocr_status_label

try:
    from lib.ocr import warm_ocr_models
except ImportError:
    # 兼容尚未更新的 lib/ocr.py
    def warm_ocr_models() -> None:
        pass
from lib.substance_check import (
    analyze_ingredients,
    load_banned_from_file,
    load_banned_from_url,
    save_banned_to_file,
)
from lib.ui_i18n import inject_zh_ui
from lib.ui_styles import APP_CSS

APP_TITLE = "冠军实验室—运动员食品风险助手"
TITLE_LINE1 = "冠军实验室"
TITLE_LINE2 = "运动员食品风险助手"
PAGE_ICON = " "


def inject_styles() -> None:
    st.markdown(APP_CSS, unsafe_allow_html=True)


def get_staff_display_name() -> str:
    try:
        if hasattr(st, "secrets") and "staff_display_name" in st.secrets:
            name = str(st.secrets["staff_display_name"]).strip()
            if name:
                return name
    except Exception:
        pass
    return "发"


def render_main_header() -> None:
    st.markdown(
        f"""
        <div class="main-header">
            <div class="line1">{TITLE_LINE1}</div>
            <div class="line2">{TITLE_LINE2}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="sub-title">上传或拍摄配料表 → 自动识别文字 → 开始检测配料</p>'
        '<p class="sub-title-notice">'
        "仅支持识别有完整配料表的食品，文字识别有误请修正后再检测<br>"
        '药品使用运动员安全用药查询系统'
        '<a href="http://yycx.chinada.cn" class="sub-title-notice-link">http://yycx.chinada.cn</a><br>'
        "禁止使用任何外来营养品"
        "</p>",
        unsafe_allow_html=True,
    )


def card_title(text: str) -> None:
    st.markdown(f'<p class="ui-card-title">{text}</p>', unsafe_allow_html=True)


def get_banned_list() -> list[str]:
    if st.session_state.get("banned_override"):
        return list(st.session_state.banned_override)

    try:
        if hasattr(st, "secrets"):
            if "banned_substances" in st.secrets:
                raw = st.secrets["banned_substances"]
                if isinstance(raw, str):
                    return [x.strip() for x in raw.splitlines() if x.strip()]
                return [str(x).strip() for x in raw if str(x).strip()]
            url = st.secrets.get("banned_list_url", "")
            if url:
                return load_banned_from_url(str(url))
    except Exception:
        pass

    return load_banned_from_file()


def render_result(ingredient_text: str, banned: list[str]) -> None:
    if not ingredient_text.strip():
        st.info("请先上传配料表、拍照或粘贴配料文字。")
        return

    check = analyze_ingredients(ingredient_text, banned)
    st.markdown('<div class="result-panel">', unsafe_allow_html=True)
    st.markdown("#### 检测结果")

    if check.should_warn:
        st.markdown('<p class="warn-badge">慎用</p>', unsafe_allow_html=True)
        if check.banned_matches:
            st.markdown(
                f'<p class="result-detail-message result-detail-message--warn">'
                f"发现 {len(check.banned_matches)} 项可能与禁用物质相关的成分，"
                f"请谨慎食用并咨询队医或反兴奋剂部门。"
                f"</p>",
                unsafe_allow_html=True,
            )
    elif not check.special_matches:
        st.markdown('<p class="safe-badge">未检出名单内禁用物质</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="result-detail-message result-detail-message--safe">'
            "在当前禁用物质名单内未匹配到相关字样。仍请以官方禁药名录与专业人士意见为准。"
            "</p>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown('<p class="safe-badge">未检出名单内禁用物质</p>', unsafe_allow_html=True)

    if check.banned_matches:
        st.markdown("**匹配项：**")
        for m in check.banned_matches:
            st.markdown(f"- **{m}**")

    if check.special_matches:
        for m in check.special_matches:
            st.markdown(
                f'<p class="match-item-special">· {m}</p>',
                unsafe_allow_html=True,
            )
        for note in check.special_notes:
            st.markdown(
                f'<p class="result-detail-message result-detail-message--special">'
                f"{note}"
                f"</p>",
                unsafe_allow_html=True,
            )

    st.markdown("</div>", unsafe_allow_html=True)


def ensure_ocr_models() -> None:
    """首次需要识别时再加载模型，避免打开页面时长时间白屏。"""
    if st.session_state.get("_ocr_models_ready"):
        return
    if not ocr_available():
        st.session_state._ocr_models_ready = True
        return
    with st.spinner("正在加载识别模型（首次约 15～30 秒，请稍候）…"):
        warm_ocr_models()
    st.session_state._ocr_models_ready = True


def resolve_image_bytes() -> bytes | None:
    if st.session_state.get("camera_bytes"):
        return st.session_state.camera_bytes
    if st.session_state.get("upload_bytes"):
        return st.session_state.upload_bytes
    return None


def run_ocr_only(image_bytes: bytes) -> str:
    ensure_ocr_models()
    with st.spinner("正在识别配料表（约 10～40 秒，请勿关闭页面）…"):
        text, err = image_to_text(image_bytes)
    if err:
        st.warning(err)
        if not ocr_available():
            st.info("请执行 `pip install -r requirements.txt`（含 CnOcr 中文识别）。")
        elif not baidu_ocr_configured():
            st.info(
                "请确认已安装中文识别依赖（`pip install -r requirements.txt`），"
                "见 `docs/免费中文识别说明.md`。"
            )
        return ""
    if not text:
        st.warning("未识别到文字，请换一张更清晰的照片或手动粘贴。")
        return ""
    st.session_state.ocr_text = text
    st.success(
        f"识别完成（引擎：{last_ocr_engine()}，共 {len(text)} 字），"
        "文字已填入右侧输入框，请核对后检测。"
    )
    return text


def start_detection(banned: list[str]) -> None:
    text = st.session_state.get("ocr_text", "").strip()
    image_bytes = resolve_image_bytes()

    if not text and image_bytes:
        ensure_ocr_models()
        with st.spinner("正在识别配料表（约 10～40 秒，请勿关闭页面）…"):
            text, err = image_to_text(image_bytes)
        if err:
            st.warning(err)
            if not ocr_available():
                st.info("请先安装文字识别：`pip install -r requirements.txt`；或配置百度云端识别。")
            return
        if not text:
            st.warning("未识别到文字，请换更清晰照片，或在右侧手动输入。")
            return
        st.session_state.ocr_text = text

    if not text:
        st.warning("请先上传/拍照，或在右侧粘贴配料文字。")
        return

    render_result(text, banned)


def render_sidebar_admin(banned: list[str]) -> list[str]:
    staff_name = get_staff_display_name()

    st.sidebar.markdown('<p class="sidebar-brand">工作人员后台</p>', unsafe_allow_html=True)
    st.sidebar.markdown(
        f'<p class="sidebar-user">当前用户：{staff_name}</p>',
        unsafe_allow_html=True,
    )

    if not st.session_state.get("admin_logged_in"):
        pwd = st.sidebar.text_input(
            "管理密码",
            type="password",
            key="admin_pwd",
            label_visibility="collapsed",
            placeholder="管理密码",
        )
        if st.sidebar.button("登录", use_container_width=True, type="primary"):
            if verify_password(pwd):
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.sidebar.error("密码错误")
        return banned

    if st.sidebar.button("退出登录", use_container_width=True):
        st.session_state.admin_logged_in = False
        st.rerun()

    with st.sidebar.expander("修改管理密码", expanded=False):
        new_pwd = st.text_input("新密码", type="password", key="admin_new_pwd")
        confirm_pwd = st.text_input("确认新密码", type="password", key="admin_confirm_pwd")
        if st.button("保存新密码", use_container_width=True, key="save_admin_pwd"):
            if not new_pwd:
                st.warning("新密码不能为空")
            elif new_pwd != confirm_pwd:
                st.error("两次输入的密码不一致")
            elif len(new_pwd) < 6:
                st.warning("密码至少 6 位")
            else:
                try:
                    save_admin_password(new_pwd)
                    st.success("密码已更新")
                except OSError:
                    st.error("无法写入本地配置，请在应用密钥文件 secrets.toml 中设置 admin_password。")

    current = list(st.session_state.get("banned_override") or banned)

    with st.sidebar.expander("当前禁用物质", expanded=False):
        for i, name in enumerate(current, 1):
            st.caption(f"{i}. {name}")

    new_item = st.sidebar.text_input("添加禁用物质", placeholder="例如：麻黄碱")
    if st.sidebar.button("添加到名单", use_container_width=True):
        item = new_item.strip()
        if item and item not in current:
            current.append(item)
            st.session_state.banned_override = current
            try:
                save_banned_to_file(current)
                st.sidebar.success("已保存")
            except OSError:
                st.sidebar.warning("云端请下载名单文件后，在代码仓库中更新。")
            st.rerun()

    remove_item = st.sidebar.selectbox("从名单移除", ["— 请选择 —"] + current)
    if st.sidebar.button("确认移除", use_container_width=True):
        if remove_item != "— 请选择 —":
            current = [x for x in current if x != remove_item]
            st.session_state.banned_override = current
            try:
                save_banned_to_file(current)
            except OSError:
                pass
            st.rerun()

    st.sidebar.download_button(
        "下载禁用物质名单",
        data=json.dumps({"substances": current}, ensure_ascii=False, indent=2),
        file_name="banned_substances.json",
        mime="application/json",
        use_container_width=True,
    )

    uploaded_json = st.sidebar.file_uploader("批量导入名单", type=["json"])
    if uploaded_json is not None:
        try:
            data = json.loads(uploaded_json.read().decode("utf-8"))
            items = data.get("substances", data)
            merged = list(dict.fromkeys([*current, *[str(x).strip() for x in items if str(x).strip()]]))
            if st.sidebar.button("确认导入", use_container_width=True):
                st.session_state.banned_override = merged
                try:
                    save_banned_to_file(merged)
                except OSError:
                    pass
                st.sidebar.success(f"已导入，共 {len(merged)} 项")
                st.rerun()
        except json.JSONDecodeError:
            st.sidebar.error("名单文件格式无效")

    return current


def main() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=PAGE_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()
    inject_zh_ui()

    defaults = {
        "admin_logged_in": False,
        "ocr_text": "",
        "upload_bytes": None,
        "camera_bytes": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    banned = get_banned_list()
    banned = render_sidebar_admin(banned)

    render_main_header()

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        with st.container(border=True):
            card_title("上传配料表照片")
            st.markdown(
                '<p class="ui-upload-hint">点击「上传图片」；支持 JPG、JPEG、PNG、WEBP。'
                "请尽量正对配料表、光线充足；小字可拍近一些再上传。</p>",
                unsafe_allow_html=True,
            )
            uploaded = st.file_uploader(
                "选择图片",
                type=["jpg", "jpeg", "png", "webp"],
                label_visibility="collapsed",
                key="file_upload",
            )
            if uploaded is not None:
                st.session_state.upload_bytes = uploaded.getvalue()
                st.image(uploaded, use_container_width=True)
                if st.button("仅识别文字", use_container_width=True, key="ocr_upload"):
                    run_ocr_only(st.session_state.upload_bytes)

            with st.expander("直接拍照识别（点击展开）", expanded=False):
                camera_photo = st.camera_input("拍摄配料表", label_visibility="collapsed", key="camera_input")
                st.markdown(
                    '<p class="ui-card-hint">若无法调用摄像头，请使用上方「上传配料表照片」。</p>',
                    unsafe_allow_html=True,
                )
                if camera_photo is not None:
                    st.session_state.camera_bytes = camera_photo.getvalue()
                    st.image(camera_photo, use_container_width=True, caption="已拍摄")
                    if st.button("仅识别文字", use_container_width=True, key="ocr_camera"):
                        run_ocr_only(st.session_state.camera_bytes)

    with col_right:
        with st.container(border=True):
            card_title("配料表文字")
            ingredient_text = st.text_area(
                "配料成分",
                value=st.session_state.get("ocr_text", ""),
                height=340,
                placeholder="例：水、白砂糖、食用盐、苯甲酸钠…",
                label_visibility="collapsed",
            )
            st.session_state.ocr_text = ingredient_text

    st.markdown('<div class="btn-detect-wrap">', unsafe_allow_html=True)
    _, btn_col, _ = st.columns([1, 2, 1])
    with btn_col:
        if st.button("开始检测配料", type="primary", use_container_width=True, key="start_detect"):
            start_detection(banned)
    st.markdown("</div>", unsafe_allow_html=True)

    with st.expander("使用说明与免责声明"):
        st.markdown(
            """
            1. 运动员：上传配料表、直接拍照，或粘贴成分文字，系统会对照禁用物质名单。

            2. 上传或拍照后点击「开始检测配料」；若识别有误，请在右侧修改文字后再检测。

            3. 中文识别默认使用 CnOcr（中文）（`pip install -r requirements.txt`），详见 `docs/免费中文识别说明.md`。

            4. 本工具仅供参考，不能替代官方禁药名录与专业判断。
            """
        )

    ocr_state = ocr_status_label() if ocr_available() else "未就绪"
    st.caption(f"禁用物质 {len(banned)} 项 · 文字识别：{ocr_state}")


if __name__ == "__main__":
    main()
