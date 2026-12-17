import json
from pathlib import Path

from openai import OpenAI
from pydantic import ValidationError

from data import ANALYSIS_TEMPERATURE, API_TIMEOUT_SECONDS, SYSTEM_PROMPT, OutputSchema


def extract_message_text(raw_text: object) -> str:
    if isinstance(raw_text, str):
        return raw_text
    if not isinstance(raw_text, list):
        return ""

    # telegram mixes strings and formatted objects
    parts = []
    for part in raw_text:
        if isinstance(part, dict):
            part = part.get("text")
        if isinstance(part, str):
            parts.append(part)
    return "".join(parts)


def parse_chat(chat_path: str | Path) -> str:
    path = Path(str(chat_path).strip("'\""))
    if not path.is_file():
        raise FileNotFoundError(f"chat file not found: {path}")

    is_telegram = path.suffix.lower() == ".json"
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        file_type = "telegram JSON" if is_telegram else "chat file"
        raise ValueError(f"{file_type} must be encoded in UTF-8") from exc

    if is_telegram:
        return parse_telegram(text)

    text = text.strip()
    if not text:
        raise ValueError("chat file is empty")
    return text


def parse_telegram(text: str) -> str:
    try:
        export = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"invalid telegram JSON at line {exc.lineno}, column {exc.colno}"
        ) from exc

    messages = export.get("messages") if isinstance(export, dict) else None
    if not isinstance(messages, list):
        raise TypeError("telegram JSON must contain a messages list")

    lines: list[str] = []
    for message in messages:
        if not isinstance(message, dict) or message.get("type") != "message":
            continue

        clean_text = " ".join(extract_message_text(message.get("text")).split())
        if not clean_text:
            continue

        sender = message.get("from") or "неизвестный"
        date = str(message.get("date") or "неизвестно когда").replace("T", " ")[:16]
        lines.append(f"[{date}] {sender}: {clean_text}")

    if not lines:
        raise ValueError("telegram export contains no text messages")

    return "\n".join(lines)


def prepare_chat(chat_path: str | Path, character_limit: int) -> tuple[str, bool]:
    if character_limit <= 0:
        raise ValueError("enter a positive number of characters")

    text = parse_chat(chat_path)
    return text[-character_limit:], len(text) > character_limit


def analyze(
    provider_url: str,
    api_key: str,
    model_name: str,
    chat_text: str,
) -> OutputSchema:
    with OpenAI(
        api_key=api_key,
        base_url=provider_url,
        timeout=API_TIMEOUT_SECONDS,
        max_retries=0,
    ) as client:
        response = client.chat.completions.create(
            model=model_name,
            temperature=ANALYSIS_TEMPERATURE,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"<chat>\n{chat_text}\n</chat>"},
            ],
            response_format={"type": "json_object"},
        )

    choices = getattr(response, "choices", None)
    if not isinstance(choices, list) or not choices:
        raise ValueError("model returned no choices")

    message = getattr(choices[0], "message", None)
    if message is None:
        raise ValueError("first model choice has no message")

    content = getattr(message, "content", None)
    if content is not None and not isinstance(content, str):
        raise ValueError("model response text must be a string")
    if content is None or not content.strip():
        raise ValueError("model returned an empty response")

    try:
        return OutputSchema.model_validate_json(content)
    except ValidationError as exc:
        raise ValueError("model response failed schema validation") from exc
