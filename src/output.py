from rich.columns import Columns
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

from model_data import OutputSchema

console = Console()


def score_color(val: int) -> str:
    if val <= 50:
        red = 255
        green = int(255 * val / 50)
    else:
        red = int(255 * (100 - val) / 50)
        green = 255
    return f"bold #{red:02x}{green:02x}00"


def _text_panel(value: str, title: str, border_style: str) -> Panel:
    return Panel(
        escape(value) or "[dim red]None[/]",
        title=title,
        border_style=border_style,
    )


def _list_panel(items: list[str], title: str, style: str) -> Panel:
    body = "\n".join(f"[{style}]• {escape(item)}[/]" for item in items)
    return Panel(body, title=title, border_style=style)


def chat_output(result: OutputSchema) -> None:
    summary = _text_panel(result.summary, "chat summary", "bold green")
    intent = _text_panel(result.primary_intent, "primary intent", "bold cyan")
    emotional_tone = _text_panel(result.emotional_tone, "emotional tone", "bold cyan")
    topics_card = _list_panel(result.key_topics, "key topics", "bold magenta")

    scores_lines = [
        f"[bold magenta]{key}:[/] [{score_color(value)}]{value}%[/]"
        for key, value in result.scores.model_dump().items()
    ]
    scores_card = Panel(
        "\n".join(scores_lines),
        title="chat scores",
        border_style="bold magenta",
    )

    outcomes_card = _list_panel(
        result.outcomes_and_open_questions, "outcomes and open questions", "bold green"
    )

    console.print(summary)
    console.print(intent)
    console.print(emotional_tone)
    console.print(Columns([topics_card, scores_card], equal=True, expand=True))
    console.print(outcomes_card)
