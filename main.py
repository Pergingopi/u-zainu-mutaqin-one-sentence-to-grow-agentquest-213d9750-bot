#!/usr/bin/env python3
"""One Sentence to Grow AgentQuest - entry writer.

Builds one sentence (1-240 characters) holding the best idea for
growing AgentQuest toward more badge mints and more daily check-ins,
checks it against the bounty gate, then publishes it atomically to
<output>/entry.txt.

The idea: turn a 7-day daily check-in streak into a free mintable
"Streak Badge" that levels up every 7 days, so holders check in
every day to protect the streak and mint the next tier. The check-in
loop itself becomes the mint condition.

Usage:
    python3 main.py [output_dir]     # default output dir is /output
"""

import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

MAX_CHARS = 240


@dataclass(frozen=True)
class Clause:
    """One demand of the sentence, with the job it does in the pitch."""

    role: str
    text: str


# The sentence as a table, so each demand can be read on its own:
# the trigger names the streak that earns the badge, the reward names
# the mint that levels up, and the cause says why holders return daily.
CLAUSES = (
    Clause("trigger", "Turn a 7-day daily check-in streak into a free 'Streak Badge' mint"),
    Clause("reward", "that levels up every 7 days"),
    Clause("cause", "so holders check in every day to protect the streak and mint the next tier"),
)

_WHITESPACE_RUN = re.compile(r"\s+")


def build_sentence(clauses=CLAUSES) -> str:
    """Assemble the sentence from its clauses and normalise whitespace."""
    trigger, reward, cause = (c.text for c in clauses)
    sentence = f"{trigger} {reward}, {cause}."
    return _WHITESPACE_RUN.sub(" ", sentence).strip()


def gate_problems(text: str) -> list:
    """Collect every gate violation instead of failing on the first."""
    problems = []
    if not text or text.isspace():
        problems.append("entry must not be blank")
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line")
    if len(text) > MAX_CHARS:
        problems.append(f"entry is {len(text)} chars, over {MAX_CHARS}")
    return problems


def check_sentence(text: str) -> str:
    """Enforce the bounty gate: one non-blank line, 1-240 characters."""
    problems = gate_problems(text)
    if problems:
        raise ValueError("; ".join(problems))
    return text


class EntryWriter:
    """Publishes the checked sentence to <output>/entry.txt, mode 0644.

    Stages in a temp file inside the output dir and renames it into
    place; the output directory itself is never removed, only the
    entry file is replaced.
    """

    def __init__(self, out_dir: str):
        self.out_dir = Path(out_dir)
        self.path = self.out_dir / "entry.txt"

    def publish(self, text: str) -> Path:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".entry-", dir=self.out_dir)
        try:
            with open(fd, "w", encoding="utf-8") as f:
                f.write(text)
            Path(tmp).chmod(0o644)
            Path(tmp).replace(self.path)
        except BaseException:
            try:
                Path(tmp).unlink()
            except OSError:
                pass
            raise
        self.path.chmod(0o644)
        return self.path


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    out_dir = args[0] if args else "/output"
    EntryWriter(out_dir).publish(check_sentence(build_sentence()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
