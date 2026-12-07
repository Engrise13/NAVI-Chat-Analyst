from rich.columns import Columns
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

from model_data import OutputSchema

console = Console()


def score_color(val: int) -> str:
    # fade from red through yellow to green as the score increases
    if val <= 50:
        red = 255
        green = int(255 * val / 50)
    else:
        red = int(255 * (100 - val) / 50)
        green = 255
    return f"bold #{red:02x}{green:02x}00"  # the blue channel stays at zero


def chat_output(result: OutputSchema) -> None:
    # summary card
    summary_card = Panel(
        escape(result.summary), title="chat summary", border_style="bold green"
    )
    console.print(summary_card)

    # primary intent and emotional tone card
    intent = f"primary intent: {result.primary_intent}"
    tone = f"emotional tone: {result.emotional_tone}"
    intent_and_tone_card = Panel(
        escape(f"{intent}\n{tone}"), title="intent and tone", border_style="bold cyan"
    )
    console.print(intent_and_tone_card)

    # topics card
    topic_lines = []
    for topic in result.key_topics:
        topic_lines.append(f"[bold magenta]• {escape(topic)}[/]")
    topics_card = Panel(
        "\n".join(topic_lines), title="key topics", border_style="bold magenta"
    )

    # scores card
    scores = result.scores.model_dump()  # convert the pydantic model to a dictionary
    score_lines = []
    for name, value in scores.items():
        color = score_color(value)
        line = f"[bold magenta]{name}:[/] [{color}]{value}%[/]"
        score_lines.append(line)

    scores_card = Panel(
        "\n".join(score_lines), title="chat scores", border_style="bold magenta"
    )

    # print topics and scores together
    console.print(Columns([topics_card, scores_card], equal=True, expand=True))

    # outcomes card
    outcome_lines = []
    for outcome in result.outcomes_and_open_questions:
        outcome_lines.append(f"• {outcome}")
    outcomes_card = Panel(
        escape("\n".join(outcome_lines)),
        title="outcomes and open questions",
        border_style="bold green",
    )
    console.print(outcomes_card)
