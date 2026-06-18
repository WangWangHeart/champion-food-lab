# 配置百度 OCR（可选，非必须）

> **不想花钱、不想注册？** 请直接使用免费的 **CnOCR**，见 [`免费中文识别说明.md`](免费中文识别说明.md)。  
> 百度 OCR 仅在你需要更高准确度、且接受注册百度云时使用。

本地 **CnOCR 完全免费**；若仍不满意，可_optional_ 配置 **百度智能云文字识别**：

- 新用户通常有 **每日免费调用次数**（以百度官网当前政策为准）
- **超出免费额度后**才可能按量计费，请在百度云控制台设置用量提醒
- 中文拍照/印刷体识别效果接近商业扫字

## 1. 注册并创建应用

1. 打开 https://cloud.baidu.com/product/ocr  
2. 登录/注册百度智能云  
3. 进入 **控制台** → **文字识别** → **创建应用**  
4. 应用名称随意，记录 **API Key** 和 **Secret Key**

## 2. 写入 Streamlit Secrets（上线后）

在 Streamlit Cloud → App → **Settings** → **Secrets**：

```toml
baidu_ocr_api_key = "你的API_Key"
baidu_ocr_secret_key = "你的Secret_Key"
```

## 3. 本地测试

复制 `.streamlit/secrets.toml.example` 为 `.streamlit/secrets.toml`，填入同上两项，重启：

```powershell
streamlit run app.py
```

页面底部应显示：**文字识别：百度 OCR（中文高精度，已配置）**

## 4. 免费额度

百度 OCR 新用户通常有 **每日免费调用次数**（以官网当前政策为准），一般够队伍日常使用。

## 5. 未配置时

未配置百度时，系统自动使用 **CnOCR 中文场景模型**（需 `pip install cnocr`），请勿仅依赖 Tesseract。
