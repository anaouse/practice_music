#!/usr/bin/env python3
"""
Interval Trainer
  - Simple Mode: fix a root note, cycle through intervals level by level
  - Random Mode: random root + random interval every question
"""

import random

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text

console = Console()

# ── Music data ────────────────────────────────────────────────────────────────

SHARP_NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

ENHARMONIC = {
    "C#": "Db",
    "Db": "C#",
    "D#": "Eb",
    "Eb": "D#",
    "F#": "Gb",
    "Gb": "F#",
    "G#": "Ab",
    "Ab": "G#",
    "A#": "Bb",
    "Bb": "A#",
}

ALL_NOTES = set(SHARP_NOTES) | set(ENHARMONIC.keys())

# (name, abbreviation, semitones)
INTERVALS = [
    ("Perfect Unison", "P1", 0),
    ("Minor 2nd", "m2", 1),
    ("Major 2nd", "M2", 2),
    ("Minor 3rd", "m3", 3),
    ("Major 3rd", "M3", 4),
    ("Perfect 4th", "P4", 5),
    ("Tritone", "TT", 6),
    ("Perfect 5th", "P5", 7),
    ("Minor 6th", "m6", 8),
    ("Major 6th", "M6", 9),
    ("Minor 7th", "m7", 10),
    ("Major 7th", "M7", 11),
    ("Perfect Octave", "P8", 12),
]

# Levels for Simple Mode — each level unlocks one more interval
LEVEL_INTERVALS = [
    [0, 12],  # Level 1  — Unison & Octave
    [0, 7, 12],  # Level 2  + Perfect 5th
    [0, 5, 7, 12],  # Level 3  + Perfect 4th
    [0, 4, 5, 7, 12],  # Level 4  + Major 3rd
    [0, 3, 4, 5, 7, 12],  # Level 5  + Minor 3rd
    [0, 2, 3, 4, 5, 7, 12],  # Level 6  + Major 2nd
    [0, 2, 3, 4, 5, 7, 9, 12],  # Level 7  + Major 6th
    [0, 2, 3, 4, 5, 7, 9, 10, 12],  # Level 8  + Minor 7th
    [0, 1, 2, 3, 4, 5, 7, 9, 10, 12],  # Level 9  + Minor 2nd
    [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 12],  # Level 10 + Tritone
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12],  # Level 11 + Minor 6th
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],  # Level 12   all
]

# ── Helpers ───────────────────────────────────────────────────────────────────


def normalize(note: str) -> str:
    note = note.strip()
    if len(note) == 1:
        return note.upper()
    return note[0].upper() + note[1:]


def note_to_index(note: str):
    note = normalize(note)
    if note in SHARP_NOTES:
        return SHARP_NOTES.index(note)
    if note in ENHARMONIC:
        canon = ENHARMONIC[note]
        if canon in SHARP_NOTES:
            return SHARP_NOTES.index(canon)
    return None


def get_target_note(root: str, semitones: int) -> str:
    idx = note_to_index(root)
    return SHARP_NOTES[(idx + semitones) % 12]


def is_correct(user_input: str, target: str) -> bool:
    ui = note_to_index(normalize(user_input))
    ti = note_to_index(target)
    if ui is None or ti is None:
        return False
    return ui == ti


def show_score(correct: int, total: int):
    color = "green" if total == 0 or correct / total >= 0.7 else "yellow"
    pct = f"  ([{color}]{correct / total * 100:.0f}%[/{color}])" if total > 0 else ""
    console.print(f"  Score: [{color}]{correct}/{total}[/{color}]{pct}")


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


def ask_question(root, interval_name, abbr, semitones, correct, total, streak, tag=""):
    """
    Print question, read answer.
    Returns (answered:bool, correct:bool, skip:bool, quit:bool, target:str)
    """
    target = get_target_note(root, semitones)

    q = Text()
    if tag:
        q.append(tag + "\n", style="dim")
    q.append("Root: ", style="dim")
    q.append(root, style="bold yellow")
    q.append("   Interval: ", style="dim")
    q.append(interval_name, style="bold cyan")
    q.append(f"  ({abbr}, {semitones} st)", style="dim")

    console.print(Panel(q, border_style="bright_black"))
    show_score(correct, total)

    try:
        raw = console.input("  [bold]Your answer:[/bold] ").strip()
    except (EOFError, KeyboardInterrupt):
        return False, False, False, True, target

    if raw.lower() == "q":
        return False, False, False, True, target
    if raw.lower() in ("s", ""):
        console.print(f"  [dim]Skipped — answer was [yellow]{target}[/yellow][/dim]\n")
        return False, False, True, False, target
    if raw.lower() == "r":
        # signal to caller to change root/level
        return False, False, False, False, "RESET"

    if normalize(raw) not in ALL_NOTES:
        console.print(f"  [red]'{raw}' isn't a valid note. Try e.g. F, C#, Bb[/red]\n")
        return False, False, True, False, target  # don't count

    ok = is_correct(raw, target)
    if ok:
        extra = f"  🔥 {streak + 1} in a row!" if streak >= 2 else ""
        console.print(f"  [bold green]✓  Correct![/bold green][yellow]{extra}[/yellow]")
    else:
        console.print(
            f"  [bold red]✗  Wrong.[/bold red]  "
            f"[dim]{root}[/dim] + [dim]{interval_name}[/dim] = "
            f"[bold yellow]{target}[/bold yellow]"
        )
    console.print()
    return True, ok, False, False, target


def show_summary(correct: int, total: int):
    if total == 0:
        body = "[bold]Session complete![/bold]\n\nNo questions answered."
    else:
        body = (
            f"[bold]Session complete![/bold]\n\n"
            f"Answered: [cyan]{total}[/cyan]   "
            f"Correct: [green]{correct}[/green]   "
            f"Wrong: [red]{total - correct}[/red]   "
            f"Accuracy: [yellow]{correct / total * 100:.1f}%[/yellow]"
        )
    console.print()
    console.print(Panel(body, border_style="cyan", title="Results"))


# ── Mode: Random ──────────────────────────────────────────────────────────────


def mode_random():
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
        name, abbr, s = random.choice(INTERVALS)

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


# ── Mode: Simple ──────────────────────────────────────────────────────────────


def pick_root():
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


def mode_simple():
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
                show_summary(correct, total)
                return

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

            # Every 10 questions offer to change
            if total % 10 == 0:
                show_score(correct, total)
                try:
                    c = (
                        console.input(
                            "  [dim]10 done! [Enter] continue  "
                            "[magenta]r[/magenta] change root/level  "
                            "[red]q[/red] quit:[/dim] "
                        )
                        .strip()
                        .lower()
                    )
                except (EOFError, KeyboardInterrupt):
                    show_summary(correct, total)
                    return
                if c == "q":
                    show_summary(correct, total)
                    return
                if c == "r":
                    change_requested = True
                    break

        if change_requested:
            show_summary(correct, total)
            console.print()
            # loop back to pick root again


# ── Main menu ─────────────────────────────────────────────────────────────────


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
            mode_simple()
        elif choice == "2":
            mode_random()
        elif choice == "q":
            break
        else:
            console.print("  [red]Enter 1, 2, or q[/red]\n")

    console.print("\n[dim]Goodbye! Keep practising 🎵[/dim]\n")


if __name__ == "__main__":
    main()
