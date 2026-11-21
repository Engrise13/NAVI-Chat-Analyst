from typing import Any

from rich.columns import Columns
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

console = Console()


def score_color(num: Any) -> str:
    try:
        val = int(num)
    except (TypeError, ValueError):
        val = 50

    val = max(0, min(100, val))
    if val <= 50:
        red = 255
        green = int(255 * val / 50)
    else:
        red = int(255 * (100 - val) / 50)
        green = 255
    return f"bold #{red:02x}{green:02x}00"


def _text_panel(value: Any, title: str, border_style: str) -> Panel:
    text = escape(str(value or ""))
    return Panel(
        text or "[dim red]None[/]",
        title=title,
        border_style=border_style,
    )


def _list_panel(items: Any, title: str, border_style: str, bullet_style: str) -> Panel:
    if isinstance(items, list) and items:
        body = "\n".join(f"[{bullet_style}]• {escape(str(item))}[/]" for item in items)
    else:
        body = "[dim red]None[/]"
    return Panel(body, title=title, border_style=border_style)


def chat_output(input_json: dict[str, Any]) -> None:
    summary = _text_panel(input_json.get("summary"), "chat summary", "bold green")
    intent = _text_panel(
        input_json.get("primary_intent"), "primary intent", "bold cyan"
    )
    emotional_tone = _text_panel(
        input_json.get("emotional_tone"), "emotional tone", "bold cyan"
    )

    topics_card = _list_panel(
        input_json.get("key_topics"), "key topics", "bold magenta", "bold magenta"
    )

    scores = input_json.get("scores")
    scores_lines = (
        [
            f"[bold magenta]{escape(str(key))}:[/] [{score_color(value)}]{escape(str(value))}%[/]"
            for key, value in scores.items()
        ]
        if isinstance(scores, dict)
        else []
    )
    scores_card = Panel(
        "\n".join(scores_lines) if scores_lines else "[dim red]None[/]",
        title="chat scores",
        border_style="bold magenta",
    )

    outcomes_card = _list_panel(
        input_json.get("outcomes_and_open_questions"),
        "outcomes and open questions",
        "bold green",
        "bold green",
    )

    console.print(summary)
    console.print(intent)
    console.print(emotional_tone)
    console.print(Columns([topics_card, scores_card], equal=True, expand=True))
    console.print(outcomes_card)
