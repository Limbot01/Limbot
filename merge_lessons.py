#!/usr/bin/env python3
"""Add friends' lessons to limbot_updated.py.

Usage: python merge_lessons.py friend1.json friend2.json
Only taught questions and answers are copied, never names or personal facts.
"""
import json
import sys
from pathlib import Path

import limbot_updated as limbo

SCRIPT = Path(__file__).with_name("limbot_updated.py")
MARKER = "CONTRACTIONS = {"


def main(paths):
    new = {}
    for path in paths:
        try:
            learned = json.loads(Path(path).read_text(encoding="utf-8"))["learned"]
            lessons = limbo.Limbo._clean_knowledge(learned)
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            print(f"Skipped {path}: {exc}")
            continue
        for question, answers in lessons.items():
            for answer in answers:
                if answer in limbo.BUILTIN.get(question, []) + new.get(question, []):
                    continue
                if input(f"{question!r} -> {answer!r}  Add? (y/n) ").strip().lower() == "y":
                    new.setdefault(question, []).append(answer)
    if not new:
        print("Nothing added.")
        return
    block = "# Lessons from friends.\nadd_replies({\n" + "".join(
        f"    {q!r}: {a!r},\n" for q, a in new.items()) + "})\n\n"
    source = SCRIPT.read_text(encoding="utf-8")
    SCRIPT.write_text(source.replace(MARKER, block + MARKER, 1), encoding="utf-8")
    print(f"Added lessons for {len(new)} question(s) to {SCRIPT.name}.")


if __name__ == "__main__":
    main(sys.argv[1:])
