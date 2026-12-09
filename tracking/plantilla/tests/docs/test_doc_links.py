"""Every relative link in the repo's docs resolves, and every backticked repo path exists.

A link that silently points nowhere is how a reader ends up trusting a document that has been
superseded. `docs/archive/` is excluded: it is frozen history and may cite deleted files. Only
files git tracks are checked, so commit (or at least `git add`) a new document before testing.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[2]

_LINK = re.compile(r"\]\(([^)\s]+)\)|(?:href|src)=\"([^\"]+)\"")
_EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|#|/|\{|\$)")
_EXCLUDED = ("docs/archive/",)  # add third-party or frozen folders here


def _docs() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "*.md", "*.html"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split("\n")
    return [path for path in out if path and not path.startswith(_EXCLUDED)]


def _text(doc: str) -> str:
    text = (ROOT / doc).read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)  # code samples are not links
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)  # nor are commented-out examples


def _broken_links(doc: str) -> list[str]:
    broken = []
    for match in _LINK.finditer(_text(doc)):
        link = (match.group(1) or match.group(2)).split("#", 1)[0]
        if not link or _EXTERNAL.match(link):
            continue
        if not (ROOT / PurePosixPath(doc).parent / unquote(link)).exists():
            broken.append(link)
    return broken


@pytest.mark.parametrize("doc", _docs())
def test_relative_links_resolve(doc):
    assert _broken_links(doc) == []


# Most docs cite files as `backticked/repo/paths` rather than links. ADRs and changelogs are
# records of their moment, and tracking docs and specs talk about files past and planned, so they
# legitimately name files that do not exist now. Adjust the top-level folders to the repo.
_REPO_PATH = re.compile(r"`((?:docs|src|scripts|tests)/[^`\s*<>{}]+?\.[a-z]{2,5})(?::[\d-]+)?`")
_HISTORICAL = re.compile(r"(^|/)CHANGELOG\.md$|^docs/architecture/decisions/|^docs/tracking/|^docs/specs/")


def _missing_repo_paths(doc: str) -> list[str]:
    return sorted({p for p in _REPO_PATH.findall(_text(doc)) if not (ROOT / p).exists()})


@pytest.mark.parametrize("doc", [d for d in _docs() if not _HISTORICAL.search(d)])
def test_cited_repo_paths_exist(doc):
    assert _missing_repo_paths(doc) == []
