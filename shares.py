from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()

# Music data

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
    [7],  # Level 1  — Perfect 5th
    [5, 7],  # Level 2  + Perfect 4th
    [4, 5, 7],  # Level 3  + Major 3rd
    [3, 4, 5, 7],  # Level 4  + Minor 3rd
    [2, 3, 4, 5, 7],  # Level 5  + Major 2nd
    [2, 3, 4, 5, 7, 9],  # Level 6  + Major 6th
    [2, 3, 4, 5, 7, 9, 10],  # Level 7  + Minor 7th
    [1, 2, 3, 4, 5, 7, 9, 10],  # Level 8  + Minor 2nd
    [1, 2, 3, 4, 5, 6, 7, 9, 10],  # Level 9  + Tritone
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],  # Level 10 + Minor 6th
    [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],  # Level 11 + Major 7th
]

# Helpers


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
