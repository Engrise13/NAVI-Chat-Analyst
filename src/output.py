from rich.columns import Columns
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import IntPrompt, Prompt

from data import DEFAULT_CHARACTER_LIMIT, OutputSchema


def print_banner(console: Console) -> None:
    console.clear()
    console.print(
        Panel(
            "open a telegram JSON export or a text log like sample_chat.txt.\n"
            f"default limit: last {DEFAULT_CHARACTER_LIMIT:,} characters.",
            title="NAVI chat analyst",
            border_style="bold green",
        )
    )


def ask_non_empty(console: Console, label: str, *, password: bool = False) -> str:
    while True:
        value = Prompt.ask(
            f"[bold green]{label}[/]", console=console, password=password
        ).strip()
        if value:
            return value
        console.print(f"[red]{label} cannot be empty[/]")


def ask_chat(console: Console) -> tuple[str, int]:
    chat_path = ask_non_empty(console, "chat export file")
    character_limit = IntPrompt.ask(
        "[bold green]character limit[/]",
        console=console,
        default=DEFAULT_CHARACTER_LIMIT,
    )
    return chat_path, character_limit


def print_truncation(console: Console, character_limit: int) -> None:
    console.print(f"sending only the last {character_limit:,} characters.")


def score_color(score: int) -> str:
    # fade from red through yellow to green as the score increases
    if score <= 50:
        red = 255
        green = int(255 * score / 50)
    else:
        red = int(255 * (100 - score) / 50)
        green = 255
    return f"bold #{red:02x}{green:02x}00"


def print_analysis(console: Console, result: OutputSchema) -> None:
    console.print(
        Panel(escape(result.summary), title="chat summary", border_style="bold green")
    )

    intent = f"[bold cyan]• primary intent: {escape(result.primary_intent)}[/]"
    tone = f"[bold cyan]• emotional tone: {escape(result.emotional_tone)}[/]"
    console.print(
        Panel(f"{intent}\n{tone}", title="intent and tone", border_style="bold cyan")
    )

    topics = "\n".join(
        f"[bold magenta]• {escape(topic)}[/]" for topic in result.key_topics
    )
    topics_card = Panel(topics, title="key topics", border_style="bold magenta")

    score_lines = []
    for name, value in result.scores.model_dump().items():
        color = score_color(value)
        score_lines.append(f"[bold magenta]• {name}:[/] [{color}]{value}%[/]")
    scores_card = Panel(
        "\n".join(score_lines), title="chat scores", border_style="bold magenta"
    )

    console.print(Columns([topics_card, scores_card], equal=True, expand=True))

    outcomes = "\n".join(
        f"• {outcome}" for outcome in result.outcomes_and_open_questions
    )
    console.print(
        Panel(
            escape(outcomes),
            title="outcomes and open questions",
            border_style="bold green",
        )
    )
