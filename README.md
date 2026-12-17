# navi chat analyst

<p align="left">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="python" />
  <img src="https://img.shields.io/badge/openai_API-compatible-412991?style=flat-square&logo=openai&logoColor=white" alt="API" />
  <img src="https://img.shields.io/badge/pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="pydantic" />
  <img src="https://img.shields.io/badge/rich-CLI-00D26A?style=flat-square" alt="rich" />
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="license" />
</p>

a terminal tool for analyzing a single telegram `.json` export or a plain-text chat log.

![navi chat analyst with a sample response](showcase.png)

## motivation

navi chat analyst makes it easier to review conversations from telegram exports and plain-text chat logs.

the tool sends the selected chat text directly to a configured openai-compatible API. using a locally hosted model allows the analysis to stay within the user's own infrastructure.

## quick start

requires python 3.10+ and an openai-compatible chat completions endpoint with a model that supports JSON mode and accepts `temperature=0.2`.

```bash
python -m pip install -r requirements.txt
python src/main.py
```

enter the provider URL, API key, and model name. choose `analyze` and try [`sample_chat.txt`](sample_chat.txt) or your own chat file.

text logs and telegram JSON exports must use UTF-8. a UTF-8 BOM is accepted.

## behavior

- reads text logs or parses telegram messages locally, then sends the last 50,000 characters by default. the limit can be changed for each analysis.
- sets a 300-second API timeout with no automatic retries.
- validates the response with pydantic and displays a summary, intent, tone, key topics, outcomes, and five scores with rich.

## structure

- [`main.py`](src/main.py) reads the provider settings and routes `analyze`.
- [`logic.py`](src/logic.py) parses the export, applies the character limit in `prepare_chat` and requests the analysis.
- [`data.py`](src/data.py) defines the limits, request temperature, system prompt and response schema.
- [`output.py`](src/output.py) prompts for settings and chat input, then renders the analysis panels.

[MIT license](LICENSE)
