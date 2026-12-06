# NAVI CHAT ANALYST
readme update pending, showcase update pending
<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/OpenAI_API-Compatible-412991?style=flat-square&logo=openai&logoColor=white" alt="API" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Rich-CLI-00D26A?style=flat-square" alt="Rich" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="License" />
</p>

A Python CLI that summarizes and scores Telegram `.json` exports and plain-text chat logs.

![NAVI Chat Analyst Showcase](showcase.png)

## Quick start

Requires Python 3.10+ and access to an OpenAI-compatible API with a model that supports JSON mode.

```bash
python -m pip install -r requirements.txt
python src/main.py
```

1. Enter your provider URL, API key, and model name.
2. Choose `analyze` and enter `sample_chat.txt` or the path to your own chat.
3. Press Enter to use the default limit of 50,000 characters or set a different limit.

If the chat exceeds the limit, the tool tells you and sends only the last characters
within that limit. Token counts depend on the model and the text.

[MIT License](LICENSE)
