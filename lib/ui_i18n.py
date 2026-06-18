"""将 Streamlit 内置英文界面文案替换为中文（保留 JPG/PNG 等图片格式缩写）。"""

from __future__ import annotations

import json

import streamlit as st
import streamlit.components.v1 as components

# 按长度降序，避免短串误替换长串的一部分
_TEXT_REPLACEMENTS: list[tuple[str, str]] = [
    ("Drag and drop files here", ""),
    ("Drag and drop file here", ""),
    ("Drag and drop", ""),
    ("Click to take a photo", "点击拍照"),
    ("File extension is not allowed", "不允许该文件扩展名"),
    ("Maximum upload size exceeded", "超出允许的上传大小"),
    ("Connection timed out", "连接超时"),
    ("Connection lost", "连接已断开"),
    ("Please try again", "请重试"),
    ("Show password text", "显示密码"),
    ("Hide password text", "隐藏密码"),
    ("Collapse sidebar", "收起侧边栏"),
    ("Expand sidebar", "展开侧边栏"),
    ("Press Enter to apply", "按 Enter 应用"),
    ("Press Enter to submit", "按 Enter 提交"),
    ("Source file changed", "源文件已更改"),
    ("Clear photo", "清除照片"),
    ("Retake photo", "重新拍照"),
    ("Take a photo", "拍照"),
    ("Take photo", "拍照"),
    ("Browse files", ""),
    ("Browse file", ""),
    ("Remove this file", "移除文件"),
    ("Remove file", "移除文件"),
    ("Single file only", "仅支持单个文件"),
    ("Uploading…", "正在上传…"),
    ("Uploading...", "正在上传…"),
    ("Running…", "运行中…"),
    ("Running...", "运行中…"),
    ("Please wait…", "请稍候…"),
    ("Please wait...", "请稍候…"),
    ("per file", "每个文件"),
    ("Download", "下载"),
    ("Cancel", "取消"),
    ("Close", "关闭"),
    ("Deploy", "部署"),
    ("Error", "错误"),
]

_ATTR_REPLACEMENTS: list[tuple[str, str]] = [
    ("Take a photo", "拍照"),
    ("Browse files", ""),
    ("Drag and drop file here", ""),
    ("Clear photo", "清除照片"),
    ("Collapse sidebar", "收起侧边栏"),
    ("Expand sidebar", "展开侧边栏"),
    ("Show password", "显示密码"),
    ("Hide password", "隐藏密码"),
]

_I18N_SCRIPT = """
<script>
(function () {
  const TEXT_MAP = __TEXT_MAP__;
  const ATTR_MAP = __ATTR_MAP__;
  function translateLimitLine(text) {
    return text.replace(
      /Limit\\s+(\\d+)\\s*MB\\s+per\\s+file\\s*([·•])\\s*/gi,
      "每个文件最大 $1MB $2 "
    ).replace(
      /Limit\\s+(\\d+)\\s*MB\\s+per\\s+file/gi,
      "每个文件最大 $1MB"
    );
  }

  function applyMap(text) {
    if (!text || !/[A-Za-z]/.test(text)) return text;
    let out = translateLimitLine(text);
    for (const [en, zh] of TEXT_MAP) {
      if (out.includes(en)) out = out.split(en).join(zh);
    }
    return out;
  }

  function translateAttributes(el) {
    for (const attr of ["aria-label", "title", "placeholder"]) {
      const val = el.getAttribute && el.getAttribute(attr);
      if (!val || !/[A-Za-z]/.test(val)) continue;
      let out = applyMap(val);
      for (const [en, zh] of ATTR_MAP) {
        if (out.includes(en)) out = out.split(en).join(zh);
      }
      if (out !== val) el.setAttribute(attr, out);
    }
  }

  function insideFileUploader(el) {
    return el && el.closest && el.closest('[data-testid="stFileUploader"]');
  }

  function walk(root) {
    if (!root) return;
    const skip = new Set(["SCRIPT", "STYLE", "TEXTAREA", "INPUT", "CODE", "PRE"]);
    if (root.nodeType === Node.TEXT_NODE) {
      if (insideFileUploader(root.parentElement)) return;
      const raw = root.textContent;
      if (!raw || !/[A-Za-z]/.test(raw)) return;
      const next = applyMap(raw);
      if (next !== raw) root.textContent = next;
      return;
    }
    if (root.nodeType !== Node.ELEMENT_NODE) return;
    if (skip.has(root.tagName)) return;
    if (!insideFileUploader(root)) translateAttributes(root);
    for (const child of root.childNodes) walk(child);
  }

  function fixUploaderButtons(doc) {
    doc.querySelectorAll("[data-testid=\"stFileUploader\"] button").forEach((btn) => {
      btn.setAttribute("aria-label", "上传图片");
      btn.querySelectorAll("span, p, label").forEach((el) => {
        if (el.closest("svg") || el.querySelector("svg")) return;
        const t = (el.textContent || "").trim();
        if (/upload|browse|上传图片/i.test(t)) el.textContent = "";
      });
    });
  }

  function targetDocument() {
    try {
      if (window.parent && window.parent !== window && window.parent.document) {
        return window.parent.document;
      }
    } catch (e) { /* cross-origin */ }
    return document;
  }

  function run() {
    const doc = targetDocument();
    if (!doc || !doc.body) return;
    walk(doc.body);
    fixUploaderButtons(doc);
  }

  run();
  const doc = targetDocument();
  const obs = new MutationObserver(() => run());
  if (doc.body) obs.observe(doc.body, { childList: true, subtree: true, characterData: true });
  let n = 0;
  const timer = setInterval(() => {
    run();
    n += 1;
    if (n >= 6) clearInterval(timer);
  }, 400);
})();
</script>
"""


def inject_zh_ui() -> None:
    script = (
        _I18N_SCRIPT.replace("__TEXT_MAP__", json.dumps(_TEXT_REPLACEMENTS, ensure_ascii=False))
        .replace("__ATTR_MAP__", json.dumps(_ATTR_REPLACEMENTS, ensure_ascii=False))
    )
    # st.html 直接注入主文档，避免 components.html 的零高度 iframe 挡住上传/输入框（鼠标变禁止）
    if hasattr(st, "html"):
        st.html(script, unsafe_allow_javascript=True)
        return
    components.html(script, height=0, width=0, scrolling=False)
