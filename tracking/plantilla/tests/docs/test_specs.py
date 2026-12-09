"""Plans (`P-n`) and specs (`S-n`) in `docs/tracking/SPECS.md` match the files in `docs/specs/`.

The status of a plan or spec lives only in SPECS.md; its content lives in `docs/specs/` while it
is open and is deleted when it closes. These tests keep both sides in step:

- IDs are declared once and "next free ID" is the highest declared + 1 (as for T and F);
- every open entry has a valid status;
- an open plan is the folder `docs/specs/P-n-<name>/` with a `plan.md`;
- an open spec is exactly one `S-n-<name>.md`, inside its plan's folder (or at the top of
  `docs/specs/` when it has no plan), and its plan is open too;
- nothing in `docs/specs/` is left without an open entry (closed work leaves no files).

If the repo has no SPECS.md, there is nothing to check.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SPECS_INDEX = ROOT / "docs" / "tracking" / "SPECS.md"
SPECS_DIR = ROOT / "docs" / "specs"

OPEN_STATUSES = {
    "P": {"DRAFT", "APPROVED", "IN PROGRESS"},
    "S": {"DRAFT", "APPROVED", "IN PROGRESS", "VERIFIED"},
}

pytestmark = pytest.mark.skipif(not SPECS_INDEX.exists(), reason="no docs/tracking/SPECS.md")


def _text() -> str:
    return re.sub(r"<!--.*?-->", "", SPECS_INDEX.read_text(encoding="utf-8"), flags=re.DOTALL)


def _declared(prefix: str, text: str) -> list[int]:
    pattern = rf"^(?:### {prefix}-(\d+) [—-]|- \*\*{prefix}-(\d+)\*\*)"
    return [int(a or b) for a, b in re.findall(pattern, text, flags=re.MULTILINE)]


def _open_entries() -> dict[str, str]:
    """`{"P-1": "<entry text>", "S-3": …}` for the entries under `## Open`."""
    section = _text().split("## Done", 1)[0].split("## Open", 1)[-1]
    entries = {}
    for chunk in re.split(r"^### ", section, flags=re.MULTILINE)[1:]:
        entries[chunk.split(" ", 1)[0]] = chunk
    return entries


def _field(entry: str, name: str) -> str | None:
    match = re.search(rf"\*\*{name}:\*\* `?([^`·\n]+?)`?\s*(?:·|$)", entry, flags=re.MULTILINE)
    return match.group(1).strip() if match else None


@pytest.mark.parametrize("prefix", ["P", "S"])
def test_ids_are_declared_once(prefix):
    ids = _declared(prefix, _text())
    assert [i for i, n in Counter(ids).items() if n > 1] == []


@pytest.mark.parametrize("prefix", ["P", "S"])
def test_next_free_id_is_highest_plus_one(prefix):
    text = _text()
    match = re.search(rf"next free ID: \*\*{prefix}-(\d+)\*\*", text)
    assert match, f"SPECS.md has no 'next free ID: **{prefix}-n**'"
    assert int(match.group(1)) == max(_declared(prefix, text), default=0) + 1


def test_open_entries_have_a_valid_status():
    bad = {
        eid: _field(entry, "Status")
        for eid, entry in _open_entries().items()
        if _field(entry, "Status") not in OPEN_STATUSES.get(eid[0], set())
    }
    assert bad == {}, f"valid open statuses: {OPEN_STATUSES}"


def test_open_plans_have_their_folder():
    plans = {eid for eid in _open_entries() if eid.startswith("P-")}
    folders = {}
    for folder in SPECS_DIR.glob("P-*"):
        match = re.match(r"(P-\d+)-", folder.name)
        assert folder.is_dir() and match, f"{folder.name}: a plan is a folder P-n-<name>/"
        folders.setdefault(match.group(1), []).append(folder)
    assert sorted(plans - folders.keys()) == [], "open plans without docs/specs/P-n-<name>/"
    assert sorted(folders.keys() - plans) == [], "plan folders with no open entry: close them"
    assert {p: f for p, f in folders.items() if len(f) > 1} == {}, "one folder per plan"
    missing = sorted(p for p, f in folders.items() if not (f[0] / "plan.md").exists())
    assert missing == [], "plan folders without plan.md"


def test_open_specs_have_one_file_in_the_right_place():
    entries = _open_entries()
    specs = {eid: entry for eid, entry in entries.items() if eid.startswith("S-")}
    files: dict[str, list[Path]] = {}
    for path in SPECS_DIR.rglob("S-*.md"):
        match = re.match(r"(S-\d+)-", path.name)
        assert match, f"{path.name}: spec files are named S-n-<name>.md"
        files.setdefault(match.group(1), []).append(path)

    assert sorted(specs.keys() - files.keys()) == [], "open specs without a file"
    assert sorted(files.keys() - specs.keys()) == [], "spec files with no open entry: close them"
    assert {s: f for s, f in files.items() if len(f) > 1} == {}, "one file per spec"

    misplaced = {}
    for sid, entry in specs.items():
        plan = _field(entry, "Plan")
        parent = files[sid][0].parent
        if plan in (None, "—", "-"):
            ok = parent == SPECS_DIR
        else:
            ok = plan in entries and parent.parent == SPECS_DIR and parent.name.startswith(f"{plan}-")
        if not ok:
            misplaced[sid] = f"Plan: {plan} but file in {parent.relative_to(ROOT)}"
    assert misplaced == {}, "a spec lives in its open plan's folder, or at docs/specs/ without one"
