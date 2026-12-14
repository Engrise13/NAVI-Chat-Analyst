from rich.console import Console
from rich.prompt import Prompt

import logic
import output

console = Console()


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
            logic.handle_analyze(console, provider_url, api_key, model_name)
        except EOFError:
            raise
        except Exception as error:  # noqa: BLE001
            console.print(str(error), style="red", markup=False, highlight=False)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        console.print()
