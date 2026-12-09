"""Tracking IDs are unique, never reused, and the "next free ID" line is right.

An entry's ID is declared where the entry lives: an open entry's `### F-n — Title` heading or a
closed entry's `- **F-n** — …` line. Mentions elsewhere (`see F-3`) are references, not
declarations. Two declarations of one ID mean it was reused; a "next free ID" that is not the
highest declared + 1 means someone is about to reuse one.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
TRACKING = ROOT / "docs" / "tracking"

FILES = {"F": TRACKING / "FOLLOW_UPS.md", "T": TRACKING / "OPEN_TOPICS.md"}


def _text(path: Path) -> str:
    return re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.DOTALL)


def _declared(prefix: str, text: str) -> list[int]:
    pattern = rf"^(?:### {prefix}-(\d+) [—-]|- \*\*{prefix}-(\d+)\*\*)"
    return [int(a or b) for a, b in re.findall(pattern, text, flags=re.MULTILINE)]


@pytest.mark.parametrize("prefix", sorted(FILES))
def test_ids_are_declared_once(prefix):
    ids = _declared(prefix, _text(FILES[prefix]))
    assert [i for i, n in Counter(ids).items() if n > 1] == []


@pytest.mark.parametrize("prefix", sorted(FILES))
def test_next_free_id_is_highest_plus_one(prefix):
    text = _text(FILES[prefix])
    match = re.search(rf"next free ID: \*\*{prefix}-(\d+)\*\*", text)
    assert match, f"{FILES[prefix].name} has no 'next free ID: **{prefix}-n**' line"
    assert int(match.group(1)) == max(_declared(prefix, text), default=0) + 1


def test_open_topics_have_no_follow_up_twin():
    """An open decision is a T only; its actions are filed once it is decided."""
    open_topics = _text(FILES["T"]).split("## Decided", 1)[0]
    open_ids = {f"T-{i}" for i in _declared("T", open_topics)}
    follow_ups = _text(FILES["F"]).split("## Done", 1)[0]
    twins = sorted(t for t in open_ids if re.search(rf"\b{t}\b", follow_ups))
    assert twins == [], f"open follow-ups cite open decisions {twins}: decide the topic first"
