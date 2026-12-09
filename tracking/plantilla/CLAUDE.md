# Agent instructions

<!-- One paragraph: what this repository is and what it does. -->

This file only routes. It holds no project state (versions, counts, what is deployed where):
state lives in `docs/tracking/` or is computed by a command.

## Hard rules

1. **Never hand-edit generated files.** `python scripts/docs/generate.py --list` names them, and
   each says so in its header; edit the source instead. CI's `docs:check` fails on drift.
2. **One fact, one place.** Link instead of copying; place documents by the rules in
   [docs/README.md](docs/README.md). After adding or editing a maintained document, run only
   `python -m pytest -q tests/docs`.
3. **Pending work goes to tracking.** A decision is a `T-n` in `docs/tracking/OPEN_TOPICS.md`,
   an action an `F-n` in `docs/tracking/FOLLOW_UPS.md`; never both. Plans and specs have their
   status only in `docs/tracking/SPECS.md`. IDs are never reused.
4. **Before closing any piece of work**, answer the questions in *New work* of
   [docs/README.md](docs/README.md): what must outlive the task moves to its document.
5. **Tracking docs are read from the base branch**, not from a feature branch's copy; changes
   to them travel in the merge request of the work that justifies them.

## Route by task

| If you are… | Read first |
|---|---|
| Starting or finishing any piece of work | *New work* in [docs/README.md](docs/README.md) |
| Placing or updating any document | [docs/README.md](docs/README.md) |
| Taking or changing an architecture decision | [docs/architecture/decisions/](docs/architecture/decisions/README.md), open decisions in [docs/tracking/OPEN_TOPICS.md](docs/tracking/OPEN_TOPICS.md) |
| Building, verifying or delegating a spec | Its entry in [docs/tracking/SPECS.md](docs/tracking/SPECS.md) and the file it links |
| Picking up pending work | [docs/tracking/FOLLOW_UPS.md](docs/tracking/FOLLOW_UPS.md) |

## Commands

```bash
python scripts/docs/generate.py          # regenerate generated docs (--check in CI)
python -m pytest -q tests/docs           # links, cited paths, tracking IDs, plans and specs
```
