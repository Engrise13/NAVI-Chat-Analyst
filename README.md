# NAVI CHAT ANALYST

<p align="left">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/OpenAI_API-Compatible-412991?style=flat-square&logo=openai&logoColor=white" alt="API" />
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Rich-CLI-00D26A?style=flat-square" alt="Rich" />
  <img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="License" />
</p>

CLI engine for structural communication analysis via OpenAI-compatible LLM endpoints. Normalizes raw Telegram `.json` or plain `.txt` chat logs, enforces strict JSON schema validation via Pydantic v2 (`extra="forbid"`), and renders quantified conversational metrics in the terminal using `rich`.

![NAVI Chat Analyst Showcase](showcase.png)

---

## Architecture

```text
[Telegram JSON / Plain TXT]
             │
             ▼
       chat_parse()        --> Normalizes timestamps, senders, and message lines
             │
             ▼
        analyze()          --> Tail-slices last N lines, calls LLM (temp=0.2, json_object)
             │
             ▼
   OutputSchema (Pydantic) --> Enforces types, [0..100] ranges, and strict field set
             │
             ▼
      chat_output()        --> Renders Rich panels and RGB-interpolated score gauges
```

---

## Evaluation Metrics

Every analyzed dialogue is scored across 5 quantitative dimensions (`[0..100]`) under a zero-hallucination analytical prompt:

| Metric | Domain |
| :--- | :--- |
| `intent_clarity` | Unambiguity and directness of participant requests and replies |
| `relevance` | Focus on the primary subject without off-topic drift |
| `constructive_quality` | Solution-oriented productivity (penalizes toxicity or circular arguments) |
| `mutual_understanding` | Shared context retention without repetitive clarification or missed cues |
| `goal_progress` | Effective advancement toward resolving the `primary_intent` |

Scores render dynamically on a continuous RGB gradient: `0` (red) → `50` (yellow) → `100` (green).

---

## Installation

Install Python dependencies:

```bash
pip install openai pydantic rich
```

---

## Execution & Modes

Run the entry point:

```bash
python main.py
```

### 1. Session Initialization (Prompted Once)
- **Provider URL:** OpenAI-compatible endpoint base (`https://api.openai.com/v1`, `http://localhost:11434/v1`, etc.).
- **API Key:** Bearer token / model access key (masked input).
- **Model Name:** Target LLM identifier (`gpt-4o-mini`, `gemini-2.5-flash`, `qwen2.5:72b`, etc.).

### 2. Analysis Loop (`analyze` / `quit`)
- **Chat export file:** Path to a Telegram export (`result.json`) or plain log (`.txt`). A bundled test dialogue is included: `sample_chat.txt`.
- **Message number:** Number of tail lines evaluated from the end of the log (default: `5000`).

---

## Validation Contract (Pydantic v2)

Responses are constrained (`response_format={"type": "json_object"}`, `temperature=0.2`) and validated against `OutputSchema` (`extra="forbid"`) to return strictly:

```json
{
  "summary": "string (2-4 sentences, strictly factual overview)",
  "primary_intent": "string (initiator target objective)",
  "key_topics": ["string (1-3 words each, 1 to 5 items)"],
  "emotional_tone": "string (derived exclusively from vocabulary and style)",
  "outcomes_and_open_questions": ["string (tangible resolutions / unresolved questions, 1 to 5 items)"],
  "scores": {
    "intent_clarity": 0,
    "relevance": 0,
    "constructive_quality": 0,
    "mutual_understanding": 0,
    "goal_progress": 0
  }
}
```

---

## Project Structure

```text
NAVI_Chat_Analyst/
├── src/
│   ├── logic.py        # Telegram JSON / plain TXT parser, tail slicer, OpenAI API pipeline
│   ├── main.py         # CLI entrypoint, session credential setup, interactive analysis loop
│   ├── model_data.py   # Pydantic v2 schemas (Scores, OutputSchema) and system prompt
│   └── output.py       # Rich terminal layout renderers and RGB score color mapping
├── .gitignore
├── LICENSE
├── README.md
├── sample_chat.txt     # Bundled test dialogue (200-line incident transcript)
└── showcase.png
```

---

## License

MIT