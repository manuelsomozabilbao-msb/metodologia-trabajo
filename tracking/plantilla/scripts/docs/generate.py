#!/usr/bin/env python3
"""Regenerate every generated document, or check that none is stale.

Each generated document is a region between `<!-- GENERATED:<name>:start -->` and
`<!-- GENERATED:<name>:end -->` markers, rebuilt by one generator from the source it describes
(ADR headers, code, config), so it cannot drift from it. `--check` regenerates in memory and
compares, so a failure names the file and the command that fixes it.

    python scripts/docs/generate.py            # write every document that changed
    python scripts/docs/generate.py --check    # exit 1 if any is stale (CI)
    python scripts/docs/generate.py --list     # names and outputs

Output must be deterministic: anything that varies between runs (a date, set order) would make
`--check` fail at random. To add a generator, write a `render()` that returns the whole new file
content and add it to `GENERATORS`.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]


def replace_region(source: str, name: str, body: str) -> str:
    """`source` with the content between the `name` markers replaced by `body`."""
    start, end = f"<!-- GENERATED:{name}:start -->", f"<!-- GENERATED:{name}:end -->"
    if start not in source or end not in source:
        raise SystemExit(f"missing markers for generated region '{name}'")
    head, rest = source.split(start, 1)
    _, tail = rest.split(end, 1)
    return f"{head}{start}\n{body}\n{end}{tail}"


# --- ADR index -----------------------------------------------------------------------------
# Every ADR opens with `# ADR-NNNN — Title` and a bullet list carrying `Status` and `Date`;
# the topics it graduates from are the `T-` / `F-` IDs in its `Graduates from` bullet.

DECISIONS = ROOT / "docs" / "architecture" / "decisions"
_TITLE = re.compile(r"^# ADR-(?P<number>\d{4}) [—-] (?P<title>.+)$", re.MULTILINE)
_FIELD = re.compile(r"^- \*\*(?P<key>[^:*]+):\*\* (?P<value>.+)$", re.MULTILINE)
_TOPIC = re.compile(r"\b[TF]-\d+\b")


def _parse_adr(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    title = _TITLE.search(text)
    if not title:
        raise SystemExit(f"{path.name}: first heading must be '# ADR-NNNN — Title'")
    header = text[title.end():].split("\n\n## ", 1)[0]
    fields = {m.group("key").strip(): m.group("value").strip() for m in _FIELD.finditer(header)}
    for key in ("Status", "Date"):
        if key not in fields:
            raise SystemExit(f"{path.name}: header has no '- **{key}:**' line")
    topics = sorted(set(_TOPIC.findall(fields.get("Graduates from", ""))), key=lambda t: (t[0], int(t[2:])))
    return {
        "number": title.group("number"),
        "title": title.group("title").strip(),
        "status": fields["Status"],
        "date": fields["Date"],
        "topics": ", ".join(topics) or "—",
        "file": path.name,
    }


def adr_index() -> str:
    adrs = [_parse_adr(p) for p in sorted(DECISIONS.glob("[0-9][0-9][0-9][0-9]-*.md"))]
    rows = [
        "| ADR | Decision | Status | Date | From |",
        "|---|---|---|---|---|",
        *(f"| [{a['number']}]({a['file']}) | {a['title']} | {a['status']} | {a['date']} | {a['topics']} |" for a in adrs),
        "",
        f"Next number: **{int(adrs[-1]['number']) + 1:04d}**." if adrs else "Next number: **0001**.",
    ]
    source = (DECISIONS / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    return replace_region(source, "adr-index", "\n".join(rows))


# --- Registry ------------------------------------------------------------------------------


@dataclass(frozen=True)
class Generator:
    name: str
    output: Path
    render: Callable[[], str]


GENERATORS = [
    Generator("adr-index", DECISIONS / "README.md", adr_index),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="Do not write; exit 1 if any document is stale.")
    parser.add_argument("--list", action="store_true", help="List generators and their outputs.")
    args = parser.parse_args(argv)

    if args.list:
        for g in GENERATORS:
            print(f"{g.name:<22} {g.output.relative_to(ROOT).as_posix()}")
        return 0

    stale: list[Path] = []
    for generator in GENERATORS:
        content = generator.render()
        path = generator.output
        current = path.read_text(encoding="utf-8").replace("\r\n", "\n") if path.exists() else None
        if content == current:
            continue
        if args.check:
            stale.append(path)
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
            print(f"wrote {path.relative_to(ROOT).as_posix()}")

    if args.check and stale:
        listing = "\n".join(f"  {p.relative_to(ROOT).as_posix()}" for p in stale)
        print(
            f"Generated documentation is out of date:\n{listing}\n\n"
            "Run `python scripts/docs/generate.py` and commit the result.",
            file=sys.stderr,
        )
        return 1
    if args.check:
        print("Generated documentation is up to date.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
