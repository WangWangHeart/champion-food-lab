# Windows 安装 OCR（图片转文字）

本项目**默认使用 RapidOCR**（中文配料表识别明显优于 Tesseract，更接近手机「图片转文字」效果）。

请先在本项目目录执行：

```powershell
pip install -r requirements.txt
```

首次运行会自动下载 RapidOCR 模型（约几十 MB）。页面底部显示 **「文字识别：RapidOCR 中文增强」** 即表示可用。

---

## 备选：Tesseract（可选，准确度较低）

若 RapidOCR 不可用，系统会尝试 Tesseract。按下面步骤安装。

## 第一步：下载安装包

1. 打开（任选其一，推荐第一个）：
   - https://github.com/UB-Mannheim/tesseract/wiki  
   - 或直接搜索 **「Tesseract UB Mannheim Windows」**
2. 下载 **64 位** 安装程序，例如：`tesseract-ocr-w64-setup-5.x.x.exe`

## 第二步：运行安装程序（重要选项）

1. 双击安装，安装路径建议保持默认：  
   `C:\Program Files\Tesseract-OCR`
2. 在 **Choose Components（选择组件）** 界面，务必展开并勾选：
   - **Chinese - Simplified**（简体中文，语言代码 `chi_sim`）
   - **English**（英文，可选但建议勾选）
3. 其余选项可默认，完成安装。

## 第三步：加入系统 PATH（让程序能找到 tesseract）

### 方法 A：安装时勾选（若有）

部分安装包有 **“Add to PATH”**，若看到请勾选。

### 方法 B：手动添加（推荐）

1. 按 `Win` 键，搜索 **「环境变量」** → 打开 **编辑系统环境变量**
2. 点击 **环境变量**
3. 在 **用户变量** 或 **系统变量** 中找到 **Path** → **编辑**
4. **新建** 一条：
   ```
   C:\Program Files\Tesseract-OCR
   ```
5. 确定保存所有窗口。

## 第四步：验证是否安装成功

1. **关闭** 所有已打开的 PowerShell / 终端窗口（必须新开才读得到 PATH）
2. 新开 PowerShell，输入：

```powershell
tesseract --version
```

应显示版本号，例如 `tesseract 5.x.x`。

3. 查看是否有中文包：

```powershell
tesseract --list-langs
```

列表中应有 **`chi_sim`**。

## 第五步：重启本网站

在项目目录执行：

```powershell
cd "c:\Users\FF\Desktop\冠军食验室—运动员食品风险助手"
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

浏览器打开 http://localhost:8501 ，再试上传图片 → **识别图片中的文字**。

页面底部若显示 **OCR：可用**，说明已就绪。

---

## 常见问题

| 问题 | 处理 |
|------|------|
| 仍提示未检测到 Tesseract | 确认路径 `C:\Program Files\Tesseract-OCR\tesseract.exe` 存在；重启电脑后再试 |
| 提示缺少 chi_sim | 重新运行安装程序 → Modify → 勾选 Chinese - Simplified |
| 识别结果乱码或为空 | 换更清晰、正对配料表的照片；光线充足 |
| 已装但仍报错 | 本项目会自动尝试默认安装路径；若装在其他盘，把该目录加入 PATH |

## 不想装在本机时

可将项目部署到 **Streamlit Cloud**（免费），云端已通过 `packages.txt` 配置 Tesseract，无需在本机安装。
