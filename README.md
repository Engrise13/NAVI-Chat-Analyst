# NAVI CHAT ANALYST

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/OpenAI_API-Compatible-412991?style=flat-square&logo=openai&logoColor=white" alt="API" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Rich-CLI-00D26A?style=flat-square" alt="Rich" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="License" />
</p>

A Python CLI that analyzes Telegram `.json` exports and plain-text `.txt` chat logs through an OpenAI-compatible API. It shows a summary and conversation scores in the terminal.

![NAVI Chat Analyst Showcase](showcase.png)

## Quick start

Requires Python 3.10+ and access to an OpenAI-compatible API with a model that supports JSON mode.

```bash
pip install -r requirements.txt
python src/main.py
```

Enter the provider URL, API key, and model name when prompted.

- `analyze` — Enter the path to a chat export or try `sample_chat.txt`. The tool sends the last 5,000 lines to the selected provider by default.
- `quit` — Exit the session.

## License

MIT
