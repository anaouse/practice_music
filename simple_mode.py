"""Simple Mode — fix a root note, cycle through intervals level by level."""

import random

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table

from main import (
    INTERVALS,
    LEVEL_INTERVALS,
    SHARP_NOTES,
    ask_question,
    normalize,
    note_to_index,
    show_score,
    show_summary,
)

console = Console()


def pick_root():
    """Let the user choose a root note."""
    console.print()
    notes_row = "  ".join(f"[bold yellow]{n}[/bold yellow]" for n in SHARP_NOTES)
    console.print(
        Panel(
            f"Available notes:\n\n  {notes_row}\n\n"
            "Enter a root note  •  [red]q[/red] back to menu",
            border_style="green",
            title="Choose Root Note",
        )
    )
    while True:
        try:
            raw = console.input("  [bold]Root note:[/bold] ").strip()
        except (EOFError, KeyboardInterrupt):
            return None
        if raw.lower() == "q":
            return None
        n = normalize(raw)
        if note_to_index(n) is not None:
            return n
        console.print(f"  [red]'{raw}' not recognised. Try C, D#, Gb …[/red]")


def pick_level(root: str):
    """Let the user choose a level."""
    console.print()
    table = Table(
        title=f"Levels  —  root [bold yellow]{root}[/bold yellow]",
        box=box.ROUNDED,
        show_lines=True,
        title_style="bold green",
        border_style="bright_black",
    )
    table.add_column("Level", style="bold cyan", width=7, justify="center")
    table.add_column("Intervals included", width=52)
    table.add_column("#", justify="center", style="dim", width=4)

    for i, pool in enumerate(LEVEL_INTERVALS, 1):
        abbrs = ", ".join(a for _, a, s in INTERVALS if s in pool)
        table.add_row(str(i), abbrs, str(len(pool)))

    console.print(table)
    console.print()

    while True:
        try:
            raw = console.input(
                f"  [bold]Level 1–{len(LEVEL_INTERVALS)}[/bold]  "
                "(or [red]q[/red] back): "
            ).strip()
        except (EOFError, KeyboardInterrupt):
            return None
        if raw.lower() == "q":
            return None
        if raw.isdigit() and 1 <= int(raw) <= len(LEVEL_INTERVALS):
            return int(raw)
        console.print(f"  [red]Enter a number 1–{len(LEVEL_INTERVALS)}[/red]")


def simple_mode():
    console.print()
    console.print(
        Panel(
            "[bold]Simple Mode[/bold]\n\n"
            "Pick a [yellow]root note[/yellow] and a [cyan]level[/cyan].\n"
            "Each level adds one more interval to practise.\n\n"
            "  [blue]s[/blue]  skip      [magenta]r[/magenta]  change root/level      [red]q[/red]  quit",
            border_style="green",
            title="🎯 Simple Mode",
        )
    )

    while True:
        root = pick_root()
        if root is None:
            break

        level = pick_level(root)
        if level is None:
            continue  # re-pick root

        pool = LEVEL_INTERVALS[level - 1]
        console.print()
        console.print(
            Rule(
                f"[bold green]Root: {root}[/bold green]   "
                f"[bold cyan]Level {level}[/bold cyan]   "
                f"[dim]{len(pool)} intervals[/dim]",
                style="bright_black",
            )
        )
        console.print()

        correct = total = streak = 0
        change_requested = False

        while True:
            s = random.choice(pool)
            name, abbr, _ = next((n, a, x) for n, a, x in INTERVALS if x == s)
            tag = f"Root fixed: {root}   Level {level}"

            answered, ok, skipped, quit_, result = ask_question(
                root, name, abbr, s, correct, total, streak, tag=tag
            )

            if quit_:
                change_requested = True
                break

            if result == "RESET":
                change_requested = True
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

        if change_requested:
            show_summary(correct, total)
            console.print()
            # loop back to pick root again
