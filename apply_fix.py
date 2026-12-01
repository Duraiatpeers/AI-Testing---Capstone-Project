"""
What this does:
    Applies the development team's corrected system prompt by writing it to
    prompt_override.txt, which the assistant reads in place of its default.

Concepts it aligns to:
    Level 3 - re-running a gate after a change to confirm the change worked

How to run it:
    python apply_fix.py            apply the fix
    python apply_fix.py --revert   put the original prompt back
"""

import os
import sys

from fixed_config import FIXED_SYSTEM_PROMPT
from warranty_app import config


def apply_fix():
    override_file = open(config.PROMPT_OVERRIDE_FILE, "w", encoding="utf-8")
    override_file.write(FIXED_SYSTEM_PROMPT)
    override_file.close()
    print("Fix applied. The assistant is now using the corrected system prompt.")
    print()
    print("Next: run your quality gate again and compare.")
    print("  pytest test_quality_gate.py -v")


def revert_fix():
    if os.path.exists(config.PROMPT_OVERRIDE_FILE):
        os.remove(config.PROMPT_OVERRIDE_FILE)
        print("Reverted. The assistant is back on its original system prompt.")
    else:
        print("Nothing to revert - no override is in place.")


def main():
    if "--revert" in sys.argv:
        revert_fix()
    else:
        apply_fix()


if __name__ == "__main__":
    main()
