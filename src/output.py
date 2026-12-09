from rich.columns import Columns
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

from model_data import OutputSchema


APP_NAME = "NAVI chat analyst"


def print_banner(console: Console, default_character_limit: int) -> None:
    console.clear()
    console.print(
        Panel(
            "open a telegram JSON export or a text log like sample_chat.txt.\n"
            f"default limit: last {default_character_limit:,} characters.",
            title=APP_NAME,
            border_style="bold green",
        )
    )


def score_color(val: int) -> str:
    # fade from red through yellow to green as the score increases
    if val <= 50:
        red = 255
        green = int(255 * val / 50)
    else:
        red = int(255 * (100 - val) / 50)
        green = 255
    return f"bold #{red:02x}{green:02x}00"  # the blue channel stays at zero


def print_analysis(console: Console, result: OutputSchema) -> None:
    summary_card = Panel(
        escape(result.summary), title="chat summary", border_style="bold green"
    )
    console.print(summary_card)

    intent = f"[bold cyan]• primary intent: {escape(result.primary_intent)}[/]"
    tone = f"[bold cyan]• emotional tone: {escape(result.emotional_tone)}[/]"
    intent_and_tone_card = Panel(
        f"{intent}\n{tone}", title="intent and tone", border_style="bold cyan"
    )
    console.print(intent_and_tone_card)

    topic_lines = []
    for topic in result.key_topics:
        topic_lines.append(f"[bold magenta]• {escape(topic)}[/]")
    topics_card = Panel(
        "\n".join(topic_lines), title="key topics", border_style="bold magenta"
    )

    scores = result.scores.model_dump()
    score_lines = []
    for name, value in scores.items():
        color = score_color(value)
        line = f"[bold magenta]• {name}:[/] [{color}]{value}%[/]"
        score_lines.append(line)
    scores_card = Panel(
        "\n".join(score_lines), title="chat scores", border_style="bold magenta"
    )

    console.print(Columns([topics_card, scores_card], equal=True, expand=True))

    outcome_lines = []
    for outcome in result.outcomes_and_open_questions:
        outcome_lines.append(f"• {outcome}")
    outcomes_card = Panel(
        escape("\n".join(outcome_lines)),
        title="outcomes and open questions",
        border_style="bold green",
    )
    console.print(outcomes_card)
