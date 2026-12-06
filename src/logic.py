import json
from pathlib import Path

from openai import OpenAI
from pydantic import ValidationError

from model_data import OutputSchema, system_prompt


def _extract_message_text(raw_text: object) -> str:
    if isinstance(raw_text, str):
        return raw_text
    if not isinstance(raw_text, list):
        return ""

    # formatted Telegram messages can mix plain strings and text objects
    parts = []
    for part in raw_text:
        if isinstance(part, dict):
            part = part.get("text")
        if isinstance(part, str):
            parts.append(part)
    return "".join(parts)  # join the pieces without adding spaces


def chat_parse(chat_path: str | Path) -> str:
    # paths pasted into the prompt may come wrapped in quotes
    path = Path(str(chat_path).strip("'\""))
    if not path.is_file():
        raise FileNotFoundError(f"Chat file not found: {path}")

    if path.suffix.lower() == ".json":
        return _parse_telegram(path)

    # some text editors add a UTF-8 BOM at the start of the file
    text = path.read_text(encoding="utf-8-sig", errors="replace").strip()
    if not text:
        raise ValueError("Chat file is empty")
    return text


def _parse_telegram(path: Path) -> str:
    try:
        content = path.read_text(encoding="utf-8-sig")
        export = json.loads(content)
    except UnicodeDecodeError as exc:
        raise ValueError("Telegram JSON must be encoded in UTF-8") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid Telegram JSON at line {exc.lineno}, column {exc.colno}"
        ) from exc

    messages = export.get("messages") if isinstance(export, dict) else None
    if not isinstance(messages, list):
        raise TypeError("Telegram JSON must contain a messages list")

    # collect one output line per text message
    lines: list[str] = []
    for msg in messages:
        if not isinstance(msg, dict) or msg.get("type") != "message":
            continue

        # collapse whitespace so each message fits on one line
        clean_text = " ".join(_extract_message_text(msg.get("text")).split())
        if not clean_text:
            continue

        sender = msg.get("from") or "неизвестный"
        date = str(msg.get("date") or "неизвестно когда").replace("T", " ")[:16]
        lines.append(f"[{date}] {sender}: {clean_text}")

    if not lines:
        raise ValueError("Telegram export contains no text messages")

    return "\n".join(lines)


def analyze(
    provider_url: str,
    api_key: str,
    model_name: str,
    chat_text: str,
) -> OutputSchema:
    client = OpenAI(api_key=api_key, base_url=provider_url, timeout=90.0, max_retries=0)
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"<chat>\n{chat_text}\n</chat>"},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,  # use a low temperature for less random output
    )

    if not response.choices:
        raise ValueError("Model returned no choices")

    content = response.choices[0].message.content
    if not content or not content.strip():
        raise ValueError("Model returned an empty response")

    # check that the JSON response matches the expected fields and score ranges
    try:
        return OutputSchema.model_validate_json(content)
    except ValidationError as exc:
        raise ValueError("Model response failed schema validation") from exc
