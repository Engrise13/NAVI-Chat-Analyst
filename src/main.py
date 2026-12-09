from functools import partial

from rich.console import Console
from rich.prompt import IntPrompt, Prompt

from logic import analyze, parse_chat
from output import print_analysis, print_banner

DEFAULT_CHARACTER_LIMIT = 50_000

console = Console()


def ask_non_empty(label: str, *, password: bool = False) -> str:
    while True:
        value = Prompt.ask(
            f"[bold green]{label}[/]", console=console, password=password
        ).strip()
        if value:
            return value
        console.print(f"[red]{label} cannot be empty[/]")


def handle_analyze(provider_url: str, api_key: str, model_name: str) -> None:
    chat_export = ask_non_empty("chat export file")
    character_limit = IntPrompt.ask(
        "[bold green]character limit[/]", console=console, default=DEFAULT_CHARACTER_LIMIT
    )
    if character_limit <= 0:
        console.print("[red]enter a positive number of characters[/]")
        return

    chat_text = parse_chat(chat_export)
    if len(chat_text) > character_limit:
        chat_text = chat_text[-character_limit:]
        console.print(f"sending only the last {character_limit:,} characters.")

    with console.status("[bold cyan]analyzing...[/]"):
        result = analyze(
            provider_url=provider_url,
            api_key=api_key,
            model_name=model_name,
            chat_text=chat_text,
        )
    print_analysis(console, result)


def main() -> None:
    print_banner(console, DEFAULT_CHARACTER_LIMIT)

    provider_url = ask_non_empty("provider URL")
    api_key = ask_non_empty("API key", password=True)
    model_name = ask_non_empty("model name")
    actions = {"analyze": partial(handle_analyze, provider_url, api_key, model_name)}

    while True:
        action = Prompt.ask(
            "[bold green]choose action[/]",
            console=console,
            choices=[*actions, "quit"],
            default="analyze",
        )
        if action == "quit":
            console.print("[red]quit[/]")
            return

        try:
            actions[action]()
        except EOFError:
            raise
        except Exception as error:  # noqa: BLE001
            console.print(str(error), style="red", markup=False, highlight=False)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        console.print()
