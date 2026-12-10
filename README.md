# ai-travel-assistant
AI 旅行助手课程项目，支持旅游问答、行程生成和历史会话管理。
# AI 旅行助手

这是一个基于 Streamlit 和 DeepSeek 的课程项目，支持旅游问答、个性化行程生成和历史会话管理。

## 项目文件

- `07.AI_travel_7.py`：最终版程序入口。
- `resource/logo.png`：页面使用的项目图标。
- `requirements.txt`：Python 运行依赖。

## 在 Windows 上运行

在项目根目录打开 PowerShell，依次执行：

```powershell
python -m pip install -r requirements.txt
$env:DEEPSEEK_API_KEY = "替换为你自己的密钥"
python -m streamlit run "07.AI_travel_7.py"
```
