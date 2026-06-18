"""V2 界面样式：深森林绿 · 浅灰 · 纯白。"""

# 设计令牌（标题偏深，按钮用略浅的深绿）
FOREST = "#1B4332"
FOREST_DARK = "#14532D"
FOREST_LIGHT = "#2D6A4F"
FOREST_BTN = "#3D6B56"
FOREST_BTN_HOVER = "#356254"
FOREST_BTN_ACTIVE = "#2F5848"
GREY_BG = "#F4F5F7"
GREY_BORDER = "#E2E5E9"
WHITE = "#FFFFFF"
TEXT_MUTED = "#5C6370"
TEXTAREA_TINT = "#F0F7F3"

APP_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {{
    font-family: "Inter", "PingFang SC", "Microsoft YaHei", sans-serif;
}}

/* 全局背景 */
.stApp {{
    background-color: {GREY_BG} !important;
}}

.main .block-container {{
    max-width: 1080px !important;
    padding-top: 1.25rem !important;
    padding-bottom: 2.5rem !important;
}}

/* 隐藏 Streamlit 默认页脚装饰 */
footer {{ visibility: hidden; height: 0; }}
#MainMenu {{ visibility: hidden; }}

/* 旧版 components.html 中文脚本：零高度 iframe 仍会盖住整页，鼠标变「禁止」 */
[data-testid="stHtml"] iframe,
iframe[title*="streamlit_components"] {{
    pointer-events: none !important;
    width: 0 !important;
    height: 0 !important;
    min-height: 0 !important;
    border: none !important;
    opacity: 0 !important;
    position: absolute !important;
    z-index: -1 !important;
}}

/* —— 侧边栏 —— */
[data-testid="stSidebar"] {{
    background-color: {WHITE} !important;
    border-right: 1px solid {GREY_BORDER} !important;
}}
[data-testid="stSidebar"] > div:first-child {{
    padding-top: 1.25rem;
}}

.sidebar-brand {{
    font-size: 1.05rem;
    font-weight: 600;
    color: {FOREST};
    letter-spacing: 0.02em;
    margin-bottom: 0.35rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
}}

[data-testid="stSidebar"] .sidebar-user {{
    font-size: 0.92rem;
    font-weight: 500;
    color: {TEXT_MUTED};
    margin-bottom: 1rem;
    padding-bottom: 0.85rem;
    border-bottom: 1px solid {GREY_BORDER};
}}

/* —— 主标题 —— */
.main-header {{
    text-align: center;
    margin: 0.5rem 0 0.35rem 0;
    padding: 0 0.5rem;
}}
.main-header .line1 {{
    font-size: clamp(1.65rem, 4vw, 2.15rem);
    font-weight: 700;
    color: {FOREST};
    letter-spacing: 0.06em;
    line-height: 1.3;
}}
.main-header .line2 {{
    font-size: clamp(1.35rem, 3.2vw, 1.75rem);
    font-weight: 600;
    color: {FOREST_DARK};
    letter-spacing: 0.04em;
    line-height: 1.35;
    margin-top: 0.25rem;
}}
.sub-title {{
    text-align: center;
    color: {TEXT_MUTED};
    font-size: 0.92rem;
    font-weight: 400;
    margin-bottom: 0.45rem;
    line-height: 1.55;
}}
.sub-title-notice {{
    text-align: center;
    color: #C92A2A;
    font-size: 0.88rem;
    font-weight: 500;
    margin: 0 0 1.35rem 0;
    line-height: 1.55;
}}
.sub-title-notice-link {{
    color: inherit;
    font-size: inherit;
    font-weight: inherit;
    text-decoration: none;
}}

/* —— 卡片（Streamlit container border） —— */
[data-testid="stVerticalBlockBorderWrapper"] {{
    background: {WHITE} !important;
    border: 1px solid {GREY_BORDER} !important;
    border-radius: 14px !important;
    padding: 0.35rem 0.5rem 0.5rem !important;
    box-shadow: 0 4px 18px rgba(27, 67, 50, 0.06) !important;
    margin-bottom: 0.25rem;
}}
[data-testid="column"] [data-testid="stVerticalBlockBorderWrapper"] {{
    height: 100%;
}}
.ui-card-title {{
    font-size: 1.02rem;
    font-weight: 600;
    color: {FOREST};
    margin: 0 0 0.85rem 0;
}}
.ui-card-divider {{
    border: none;
    border-top: 1px solid {GREY_BORDER};
    margin: 1.1rem 0 1rem 0;
}}
.ui-card-hint {{
    font-size: 0.82rem;
    color: {TEXT_MUTED};
    margin-top: 0.5rem;
    line-height: 1.45;
}}
.ui-upload-hint {{
    font-size: 0.88rem;
    color: {TEXT_MUTED};
    margin: 0 0 0.65rem 0;
    line-height: 1.5;
}}
/* 隐藏上传区英文体积/格式说明（上方已有中文提示，格式缩写保留在提示中） */
[data-testid="stFileUploader"] section small {{
    display: none !important;
}}
/* 上传区：隐藏拖放提示 */
[data-testid="stFileUploader"] section > div > div > span {{
    display: none !important;
}}

/* 配料表文字区浅绿底 */
[data-testid="stTextArea"] textarea {{
    background-color: {TEXTAREA_TINT} !important;
    border: 1px solid #C8DDD0 !important;
    border-radius: 10px !important;
    font-size: 0.95rem !important;
    line-height: 1.55 !important;
}}
[data-testid="stTextArea"] textarea:focus {{
    border-color: {FOREST_LIGHT} !important;
    box-shadow: 0 0 0 2px rgba(45, 106, 79, 0.15) !important;
}}

/* 主按钮与侧边栏绿色按钮（略浅的深绿） */
div[data-testid="stButton"] > button[kind="primary"],
div[data-testid="stButton"] > button[data-testid="baseButton-primary"] {{
    background-color: {FOREST_BTN} !important;
    border: none !important;
    color: {WHITE} !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    padding: 0.65rem 2rem !important;
    border-radius: 10px !important;
    letter-spacing: 0.04em;
    box-shadow: 0 4px 12px rgba(61, 107, 86, 0.28);
}}
div[data-testid="stButton"] > button[kind="primary"]:hover {{
    background-color: {FOREST_BTN_HOVER} !important;
}}
div[data-testid="stButton"] > button[kind="primary"]:active {{
    background-color: {FOREST_BTN_ACTIVE} !important;
}}

.btn-detect-wrap {{
    display: flex;
    justify-content: center;
    margin: 1.35rem auto 0.75rem;
    max-width: 420px;
}}

/* 次要按钮 */
div[data-testid="stButton"] > button[kind="secondary"] {{
    border-color: #B8C9BE !important;
    color: {FOREST_BTN} !important;
    border-radius: 8px !important;
}}
div[data-testid="stButton"] > button:not([kind="primary"]):not(.sidebar-fold-btn) {{
    border-color: #C5D4CA !important;
    color: {FOREST_BTN} !important;
}}

/* 上传 / 相机 */
[data-testid="stFileUploader"] section {{
    border: 1px dashed #B8C9BE !important;
    border-radius: 10px !important;
    background: {GREY_BG} !important;
}}
div[data-testid="stCameraInput"] {{
    max-width: 100% !important;
}}

/* 上传按钮：仅保留图标 + 一处「上传图片」 */
[data-testid="stFileUploader"] section button {{
    display: inline-flex !important;
    align-items: center !important;
    gap: 0.35rem !important;
    font-size: 0 !important;
}}
[data-testid="stFileUploader"] section button svg {{
    width: 1.1rem !important;
    height: 1.1rem !important;
    flex-shrink: 0 !important;
}}
[data-testid="stFileUploader"] section button span:not(:has(svg)),
[data-testid="stFileUploader"] section button p {{
    display: none !important;
}}
[data-testid="stFileUploader"] section button::after {{
    content: "上传图片";
    font-size: 0.9rem !important;
    line-height: 1.4 !important;
    color: {FOREST_BTN} !important;
    font-weight: 600 !important;
}}
div[data-testid="stCameraInput"] button {{
    font-size: 0 !important;
    position: relative;
}}
div[data-testid="stCameraInput"] button[aria-label*="photo" i]::after,
div[data-testid="stCameraInput"] button[aria-label*="Photo" i]::after {{
    content: "拍照";
    font-size: 0.875rem !important;
    position: absolute;
    left: 50%;
    top: 50%;
    transform: translate(-50%, -50%);
}}
@media (min-width: 769px) {{
    div[data-testid="stCameraInput"] > div,
    div[data-testid="stCameraInput"] > div > div {{
        max-height: 175px !important;
        overflow: hidden !important;
    }}
    div[data-testid="stCameraInput"] video,
    div[data-testid="stCameraInput"] img {{
        max-height: 155px !important;
        object-fit: contain !important;
    }}
}}

/* 结果徽章 */
.warn-badge {{
    display: inline-block;
    background: #C92A2A;
    color: #fff !important;
    font-size: 1.65rem;
    font-weight: 700;
    padding: 0.35rem 1.15rem;
    border-radius: 8px;
    letter-spacing: 0.12em;
    margin: 0.35rem 0 0.75rem 0;
}}
.safe-badge {{
    display: inline-block;
    background: {FOREST_LIGHT};
    color: #fff !important;
    font-size: 1.1rem;
    font-weight: 600;
    padding: 0.35rem 1rem;
    border-radius: 8px;
    margin: 0.35rem 0 0.75rem 0;
}}

.result-panel {{
    background: {WHITE};
    border: 1px solid {GREY_BORDER};
    border-radius: 12px;
    padding: 1rem 1.25rem;
    margin-top: 0.75rem;
    box-shadow: 0 2px 12px rgba(27, 67, 50, 0.05);
}}

/* 检测结果说明（累计加大 9 个字号） */
.result-detail-message {{
    font-size: 2.125rem;
    line-height: 1.65;
    margin: 0.5rem 0 0.75rem 0;
    padding: 0.85rem 1rem;
    border-radius: 8px;
    font-weight: 500;
}}
.result-detail-message--safe {{
    background: #E8F5E9;
    color: #1B5E20;
    border: 1px solid #C8E6C9;
}}
.result-detail-message--warn {{
    background: #FFEBEE;
    color: #B71C1C;
    border: 1px solid #FFCDD2;
}}
.special-badge {{
    display: inline-block;
    background: #F59F00;
    color: #fff !important;
    font-size: 1.1rem;
    font-weight: 600;
    padding: 0.35rem 1rem;
    border-radius: 8px;
    margin: 0.35rem 0 0.75rem 0;
}}
.result-detail-message--special {{
    background: #FFF8E1;
    color: #B8860B;
    border: 1px solid #FFE082;
}}
.match-item-special {{
    color: #D97706;
    font-size: 1.05rem;
    font-weight: 600;
    margin: 0.2rem 0;
    line-height: 1.5;
}}

/* 手机 */
@media (max-width: 768px) {{
    .main .block-container {{
        padding-left: 0.75rem !important;
        padding-right: 0.75rem !important;
    }}
    [data-testid="stHorizontalBlock"] {{
        flex-direction: column !important;
    }}
    [data-testid="stHorizontalBlock"] > [data-testid="column"] {{
        width: 100% !important;
        min-width: 100% !important;
    }}
    .btn-detect-wrap {{
        max-width: 100%;
    }}
}}
</style>
"""
