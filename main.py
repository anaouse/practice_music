from rich import box
from rich.panel import Panel
from rich.table import Table

from shares import INTERVALS, console

# Main menu


def show_interval_table():
    table = Table(
        title="Interval Reference",
        box=box.ROUNDED,
        show_lines=True,
        title_style="bold cyan",
        border_style="bright_black",
    )
    table.add_column("Abbr", style="bold yellow", width=6)
    table.add_column("Interval", style="white", width=18)
    table.add_column("Semitones", justify="center", style="cyan", width=10)
    for name, abbr, semis in INTERVALS:
        table.add_row(abbr, name, str(semis))
    console.print(table)


def main():
    console.print()
    show_interval_table()
    console.print()

    while True:
        console.print(
            Panel(
                "[bold cyan]1[/bold cyan]  🎯  Simple Mode  — fix a root note, choose a level\n"
                "[bold yellow]2[/bold yellow]  🎲  Random Mode — random root & interval every question\n"
                "[bold red]q[/bold red]  ✕   Quit",
                title="Interval Trainer",
                border_style="cyan",
            )
        )
        try:
            choice = console.input("  [bold]Choose mode:[/bold] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break

        if choice == "1":
            from simple_mode import simple_mode

            simple_mode()
        elif choice == "2":
            from random_mode import random_mode

            random_mode()
        elif choice == "q":
            break
        else:
            console.print("  [red]Enter 1, 2, or q[/red]\n")

    console.print("\n[dim]Goodbye! Keep practising 🎵[/dim]\n")


if __name__ == "__main__":
    main()
