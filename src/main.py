from rich.console import Console
from rich.panel import Panel
from rich.prompt import IntPrompt, Prompt

from logic import analyze, chat_parse
from output import chat_output

BANNER_TEXT = f"""
chat analysis engine built with [bold cyan]Python[/]
[bold magenta]details needed:[/]
[dim]{"─" * 42}[/]
• [bold green]provider URL[/]       OpenAI-compatible endpoint
• [bold green]API key[/]            model access token
• [bold green]model name[/]         target LLM identifier
[dim]{"─" * 42}[/]
• [bold green]chat export file[/]   Telegram .json or plain .txt log
• [bold green]message number[/]     lines from the end (default: 5000)
"""


def _ask_non_empty(label: str, *, password: bool = False) -> str:
    while True:
        value = Prompt.ask(f"[bold green]{label}[/]", password=password).strip()
        if value:
            return value
        console.print(f"[red]{label} cannot be empty[/]")


def main() -> None:
    console.clear()
    console.print(
        Panel(BANNER_TEXT, title="NAVI chat analyst v1.0", border_style="bold green")
    )

    provider_url = _ask_non_empty("provider URL")
    api_key = _ask_non_empty("API key", password=True)
    model_name = _ask_non_empty("model name")

    while True:
        try:
            action = Prompt.ask(
                "[bold green]choose action[/]",
                choices=["analyze", "quit"],
                default="analyze",
            )
            if action == "quit":
                console.print("[red]Quit![/]")
                break

            chat_export = _ask_non_empty("chat export file")
            message_number = IntPrompt.ask(
                "[bold green]message number[/]", default=5000
            )
            if message_number <= 0:
                console.print("[red]message number must be greater than 0[/]")
                continue

            chat_text = chat_parse(chat_export)
            with console.status("[bold cyan]analyzing...[/]"):
                result = analyze(
                    provider_url=provider_url,
                    api_key=api_key,
                    model_name=model_name,
                    chat_text=chat_text,
                    message_number=message_number,
                )
            chat_output(result)

        except EOFError:
            raise
        except Exception as error:  # noqa: BLE001
            console.print(str(error), style="red", markup=False)


console = Console()

if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        console.print()
