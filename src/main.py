from rich.console import Console
from rich.prompt import Prompt

import logic
import output

console = Console()


def handle_analyze(
    console: Console, provider_url: str, api_key: str, model_name: str
) -> None:
    chat_path, character_limit = output.ask_chat(console)
    chat_text, truncated = logic.prepare_chat(chat_path, character_limit)
    if truncated:
        output.print_truncation(console, character_limit)

    with console.status("[bold cyan]analyzing...[/]"):
        result = logic.analyze(
            provider_url=provider_url,
            api_key=api_key,
            model_name=model_name,
            chat_text=chat_text,
        )
    output.print_analysis(console, result)


def main() -> None:
    output.print_banner(console)

    provider_url = output.ask_non_empty(console, "provider URL")
    api_key = output.ask_non_empty(console, "API key", password=True)
    model_name = output.ask_non_empty(console, "model name")

    while True:
        action = Prompt.ask(
            "[bold green]choose action[/]",
            console=console,
            choices=["analyze", "quit"],
            default="analyze",
        )
        if action == "quit":
            console.print("[red]quit[/]")
            return

        try:
            handle_analyze(console, provider_url, api_key, model_name)
        except EOFError:
            raise
        except Exception as error:  # noqa: BLE001
            console.print(str(error), style="red", markup=False, highlight=False)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        console.print()
