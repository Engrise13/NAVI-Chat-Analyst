import json
from pathlib import Path

from openai import OpenAI
from pydantic import ValidationError
from rich.console import Console

import output
from data import ANALYSIS_TEMPERATURE, API_TIMEOUT_SECONDS, SYSTEM_PROMPT, OutputSchema


def extract_message_text(raw_text: object) -> str:
    if isinstance(raw_text, str):
        return raw_text
    if not isinstance(raw_text, list):
        return ""

    # formatted telegram messages can mix plain strings and text objects
    parts = []
    for part in raw_text:
        if isinstance(part, dict):
            part = part.get("text")
        if isinstance(part, str):
            parts.append(part)
    return "".join(parts)


def parse_chat(chat_path: str | Path) -> str:
    # paths pasted into the prompt may come wrapped in quotes
    path = Path(str(chat_path).strip("'\""))
    if not path.is_file():
        raise FileNotFoundError(f"chat file not found: {path}")

    is_telegram = path.suffix.lower() == ".json"
    # some text editors add a UTF-8 BOM at the start of the file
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

        # collapse whitespace so each message fits on one line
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
    client = OpenAI(
        api_key=api_key,
        base_url=provider_url,
        timeout=API_TIMEOUT_SECONDS,
        max_retries=0,
    )
    response = client.chat.completions.create(
        model=model_name,
        temperature=ANALYSIS_TEMPERATURE,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"<chat>\n{chat_text}\n</chat>"},
        ],
        response_format={"type": "json_object"},
    )

    if not response.choices:
        raise ValueError("model returned no choices")

    content = response.choices[0].message.content
    if content is not None and not isinstance(content, str):
        raise ValueError("model response text must be a string")
    if content is None or not content.strip():
        raise ValueError("model returned an empty response")

    try:
        return OutputSchema.model_validate_json(content)
    except ValidationError as exc:
        raise ValueError("model response failed schema validation") from exc


def handle_analyze(
    console: Console, provider_url: str, api_key: str, model_name: str
) -> None:
    chat_path, character_limit = output.ask_chat(console)
    chat_text, truncated = prepare_chat(chat_path, character_limit)
    if truncated:
        output.print_truncation(console, character_limit)

    with console.status("[bold cyan]analyzing...[/]"):
        result = analyze(
            provider_url=provider_url,
            api_key=api_key,
            model_name=model_name,
            chat_text=chat_text,
        )
    output.print_analysis(console, result)
