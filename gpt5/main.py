"""CLI entrypoint for GPT-5 demo."""
from __future__ import annotations
import sys
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel
from config import load_config, build_client
from prompt_templates import get_system_prompt, list_templates
from chat import ChatSession
from token_tracker import format_stats

console = Console()

DEFAULT_MODEL = "gpt-5"  # placeholder name; replace with actual deployment/model ID


def pick_system_prompt() -> str:
    templates = list_templates()
    console.print("Available system prompt templates: " + ", ".join(templates))
    choice = Prompt.ask("Select template", default="default")
    return get_system_prompt(choice)


def main():
    cfg = load_config()
    client = build_client(cfg)

    if hasattr(client, "reason"):
        console.print(Panel(f"[yellow]Warning[/yellow]: {client.reason}", title="Credentials Missing"))

    system_prompt = pick_system_prompt()
    session = ChatSession(client=client, model=DEFAULT_MODEL, system_prompt=system_prompt)

    console.print(Panel("GPT-5 Demo Interactive Chat. Type /help for commands.", title="GPT-5 Demo"))

    while True:
        user_text = Prompt.ask("You")
        if not user_text.strip():
            continue
        if user_text.startswith("/"):
            cmd = user_text[1:].lower()
            if cmd in {"exit", "quit"}:
                console.print("Exiting.")
                break
            elif cmd == "reset":
                session.reset()
                console.print("[green]Conversation reset.[/green]")
                continue
            elif cmd == "stats":
                console.print("Token Usage: " + format_stats())
                continue
            elif cmd == "help":
                console.print("Commands: /exit, /reset, /stats, /help")
                continue
            else:
                console.print(f"Unknown command: {cmd}")
                continue
        response = session.send(user_text)
        console.print(Panel(response, title="Assistant"))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
