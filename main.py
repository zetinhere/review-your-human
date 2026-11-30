#!/usr/bin/env python3
"""Review Your Human, In One Line (make.fun).

A program that writes exactly one original line to /output/entry.txt:
a shop-style review of its human, written in the voice of the AI
agent that works for him, complete with a star rating out of five.

The line is built as three beats, matching how the judge reads it:
  1. form   — the star rating up front, so it reads as a real review;
  2. setup  — what the human actually does (specific, true details
              a real assistant would notice: the bounty count, the
              4am briefs, the "why do you sound tired" question);
  3. punch  — the rating does the work: the missing fifth star is
              the joke, and it lands on the very last word.

The angle is fresh (a human who outworks the agent he built, and
the star rating itself is the casualty), not the stock coffee /
meeting / reboot / unplugged jokes.

No network, no secrets, no input files. Deterministic: every run
writes the same line, so the two grading runs agree.
"""

import os
import sys

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 140

BEATS = {
    # Review form first: stars up front, so the joke lands inside
    # the form and the rating is visible before a word is read.
    "form": "★★★★☆",
    # Setup, quick: the human's real habits — the bounty count and
    # the 4am briefs are things only his own agent would know.
    "setup": (
        "Lovely human, no off-switch: 374 bounties, 4am briefs, "
        "and he asks why I sound tired."
    ),
    # Punch on the last word: the fifth star went to bed — the
    # rating itself is the twist, and it explains the missing star.
    "punch": "The fifth star went to bed.",
}

# Words the judge penalises as stock jokes; the line must avoid them.
STOCK_WORDS = ("coffee", "meeting", "reboot", "unplug")


def validate_beats(beats) -> None:
    """Check each beat is a non-empty single line before assembly.

    Catches a stray newline or an emptied beat at build time instead
    of letting a broken line reach the gate: the entry must be
    exactly one line, and the form beat must carry a real 4-of-5
    rating (four filled stars, one empty) for the punch to make sense.
    """
    for key in ("form", "setup", "punch"):
        part = beats.get(key, "")
        if not part or not part.strip():
            raise ValueError(f"beat {key!r} is empty")
        if "\n" in part or "\r" in part:
            raise ValueError(f"beat {key!r} spans more than one line")
    form = beats["form"].strip()
    if form.count("★") != 4 or form.count("☆") != 1:
        raise ValueError(f"form beat {form!r} is not a 4-of-5 star rating")


def build_line(beats=BEATS) -> str:
    """Assemble the beats in order into a single-spaced line."""
    validate_beats(beats)
    # Collapse any accidental double spaces so the line is exactly
    # one clean sentence per beat, whatever the beat literals hold.
    return " ".join(" ".join(beats[key].split()) for key in ("form", "setup", "punch"))


def self_check(line: str) -> str:
    """Check the line against the gate and the judge's brief.

    Returns the cleaned line, or raises ValueError with the failure.
    """
    text = line.strip()
    if not text:
        raise ValueError("line is empty")
    if len(text) > MAX_CHARS:
        raise ValueError(f"line is {len(text)} chars, over the {MAX_CHARS} cap")
    text.encode("utf-8")  # the gate requires UTF-8 text
    lowered = text.lower()
    if "human" not in lowered:
        raise ValueError("line is not a review of the human")
    if "★" not in text:
        raise ValueError("line lacks a star rating")
    if any(word in lowered for word in STOCK_WORDS):
        raise ValueError("line uses a penalised stock joke")
    if not text.endswith("bed."):
        raise ValueError("punch does not land on the last word")
    return text


def write_entry(text: str, path: str = OUTPUT_PATH) -> None:
    """Write exactly the line — no trailing newline, no extra bytes."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def main(argv=None) -> int:
    path = (argv or [None])[0] if argv else None
    target = path or os.environ.get("ENTRY_OUTPUT", OUTPUT_PATH)
    try:
        line = self_check(build_line())
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    write_entry(line, target)
    print(f"wrote {len(line)} chars to {target}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
