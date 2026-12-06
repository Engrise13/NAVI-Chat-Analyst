from rich.console import Console
from rich.panel import Panel
from rich.prompt import IntPrompt, Prompt

from logic import analyze, chat_parse
from output import chat_output

DEFAULT_CHARACTER_LIMIT = 50_000

console = Console()


def _ask_non_empty(label: str, *, password: bool = False) -> str:
    while True:
        value = Prompt.ask(f"[bold green]{label}[/]", password=password).strip()
        if value:
            return value
        console.print(f"[red]{label} cannot be empty[/]")


def main() -> None:
    console.clear()
    console.print(
        Panel(
            "Open a Telegram JSON export or a text log like sample_chat.txt.\n"
            f"Default limit: last {DEFAULT_CHARACTER_LIMIT:,} characters.",
            title="NAVI chat analyst v1.0",
            border_style="bold green",
        )
    )

    provider_url = _ask_non_empty("provider URL")
    api_key = _ask_non_empty("API key", password=True)
    model_name = _ask_non_empty("model name")

    while True:
        action = Prompt.ask(
            "[bold green]choose action[/]",
            choices=["analyze", "quit"],
            default="analyze",
        )
        if action == "quit":
            console.print("[red]Quit![/]")
            return

        chat_export = _ask_non_empty("chat export file")
        character_limit = IntPrompt.ask(
            "[bold green]character limit[/]", default=DEFAULT_CHARACTER_LIMIT
        )
        if character_limit <= 0:
            console.print("[red]enter a positive number of characters[/]")
            continue

        try:
            chat_text = chat_parse(chat_export)
            if len(chat_text) > character_limit:
                chat_text = chat_text[-character_limit:]
                console.print(f"Sending only the last {character_limit:,} characters.")
            with console.status("[bold cyan]analyzing...[/]"):
                result = analyze(
                    provider_url=provider_url,
                    api_key=api_key,
                    model_name=model_name,
                    chat_text=chat_text,
                )
            chat_output(result)

        except Exception as error:  # noqa: BLE001
            console.print(str(error), style="red", markup=False)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        console.print()
