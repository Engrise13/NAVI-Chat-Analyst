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


def _panel(
    value: str,
    title: str,
    border_style: str,
    *,  # require markup to be passed by name
    markup: bool = False,
) -> Panel:
    if not markup:
        value = escape(value)
    return Panel(value, title=title, border_style=border_style)


def chat_output(result: OutputSchema) -> None:
    console.print(_panel(result.summary, "chat summary", "bold green"))

    intent = f"primary intent: {result.primary_intent}"
    tone = f"emotional tone: {result.emotional_tone}"
    console.print(_panel(f"{intent}\n{tone}", "intent and tone", "bold cyan"))

    topic_lines = []
    for topic in result.key_topics:
        topic_lines.append(f"[bold magenta]• {escape(topic)}[/]")
    topics_card = _panel(
        "\n".join(topic_lines), "key topics", "bold magenta", markup=True
    )

    scores = result.scores.model_dump()  # convert the Pydantic model to a dictionary
    score_lines = []
    for name, value in scores.items():
        color = score_color(value)
        line = f"[bold magenta]{name}:[/] [{color}]{value}%[/]"
        score_lines.append(line)

    scores_card = _panel(
        "\n".join(score_lines), "chat scores", "bold magenta", markup=True
    )
    console.print(Columns([topics_card, scores_card], equal=True, expand=True))

    outcome_lines = []
    for outcome in result.outcomes_and_open_questions:
        outcome_lines.append(f"• {outcome}")
    outcomes_card = _panel(
        "\n".join(outcome_lines), "outcomes and open questions", "bold green"
    )
    console.print(outcomes_card)
