"""Random Mode — random root + random interval every question."""

import random

from rich.console import Console
from rich.panel import Panel

from main import (
    INTERVALS,
    SHARP_NOTES,
    ask_question,
    show_summary,
)

console = Console()


def random_mode():
    console.print()
    console.print(
        Panel(
            "[bold]Random Mode[/bold]\n\n"
            "Root note [yellow]and[/yellow] interval are both randomised each question.\n\n"
            "  [blue]s[/blue]  skip      [red]q[/red]  quit",
            border_style="yellow",
            title="🎲 Random Mode",
        )
    )
    console.print()

    correct = total = streak = 0

    while True:
        root = random.choice(SHARP_NOTES)
        name, abbr, s = random.choice([i for i in INTERVALS if i[2] not in (0, 12)])

        answered, ok, skipped, quit_, _ = ask_question(
            root, name, abbr, s, correct, total, streak
        )
        if quit_:
            break
        if skipped or not answered:
            streak = 0
            continue
        total += 1
        if ok:
            correct += 1
            streak += 1
        else:
            streak = 0

    show_summary(correct, total)
