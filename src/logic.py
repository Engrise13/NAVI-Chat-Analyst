import json
from pathlib import Path
from typing import Any

from openai import OpenAI
from pydantic import ValidationError

from model_data import OutputSchema, system_prompt


def _extract_message_text(raw_text: Any) -> str:
    if isinstance(raw_text, list):
        parts = [
            item if isinstance(item, str) else str(item.get("text", ""))
            for item in raw_text
            if isinstance(item, (str, dict))
        ]
        text = "".join(parts)
    else:
        text = str(raw_text)

    return " ".join(text.split())


def chat_parse(chat_path: str | Path) -> str:
    path = Path(str(chat_path).strip("'\""))
    if not path.is_file():
        raise FileNotFoundError(f"Chat file not found: {path}")

    content = path.read_text(encoding="utf-8", errors="replace")
    try:
        json_content = json.loads(content)
    except json.JSONDecodeError:
        return content.strip()

    if not isinstance(json_content, dict):
        return content.strip()

    messages = json_content.get("messages")
    if not isinstance(messages, list):
        return content.strip()

    lines: list[str] = []
    for msg in messages:
        if not isinstance(msg, dict) or msg.get("type") != "message":
            continue

        clean_text = _extract_message_text(msg.get("text", ""))
        if not clean_text:
            continue

        sender = msg.get("from") or "неизвестный"
        date = str(msg.get("date") or "неизвестно когда").replace("T", " ")[:16]
        lines.append(f"[{date}] {sender}: {clean_text}")

    return "\n".join(lines)


def analyze(
    provider_url: str,
    api_key: str,
    model_name: str,
    chat_text: str,
    message_number: int,
) -> dict[str, Any]:
    lines = chat_text.splitlines()
    recent_chat = "\n".join(lines[-message_number:] if message_number > 0 else [])

    client = OpenAI(api_key=api_key, base_url=provider_url)
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"<chat>\n{recent_chat}\n</chat>"},
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
    )

    content = response.choices[0].message.content
    if not content:
        raise ValueError("Model returned an empty response")

    try:
        parsed = OutputSchema.model_validate_json(content)
    except ValidationError as exc:
        raise ValueError("Model response failed schema validation") from exc

    return parsed.model_dump()
