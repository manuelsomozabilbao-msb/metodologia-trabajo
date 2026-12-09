# Follow-ups

Outstanding **actions** — things someone has to do that cannot be done right now because they
wait on a person, an external party, or another piece of work. Actions that can just be done
should be done, not filed.

**Review trigger:** before every release, and when closing any topic.

## What lives where

| Document | Holds | An entry closes when |
|---|---|---|
| [`OPEN_TOPICS.md`](OPEN_TOPICS.md) | Open **decisions** (T-n): problem, options, questions | It is decided and graduates to an ADR |
| [`../architecture/decisions/`](../architecture/decisions/README.md) | Decided **architecture** (ADR-NNNN) | Superseded by a later ADR |
| [`SPECS.md`](SPECS.md) | **Plans** (P-n) and **specs** (S-n) being built, and their status | The plan or spec is closed or dropped |
| **this file** | Outstanding **actions** (F-n): what, who, trigger, link | Someone does the thing |

## Entry rules

- An open entry is a `###` heading plus one metadata line and at most ~6 lines: what to do,
  why now, and a link to wherever the detail lives. Specs, analyses and logs go elsewhere;
  history is in git.
- Metadata line: `**Owner:** · **Priority:** · **Trigger:** · **Tracker:**` (external task
  link or `—`).
- **Priority:** `High` = blocks a release or a client deliverable · `Medium` = should land this
  cycle · `Low` = do when its trigger fires.
- Closed entries move to *Done* as one line, with the commit or MR that closed them.
- **IDs are never reused** — next free ID: **F-2**.

## Open

### F-1 — Example: replace this entry with the first real action

**Owner:** — · **Priority:** Low · **Trigger:** project setup · **Tracker:** —

Delete this entry when the first real one is filed. Keep the next free ID above at 2: the
ID F-1 is used once it exists, even for an example.

## Done

<!-- - **F-n** — Title · YYYY-MM-DD · commit `abc1234` / MR !n -->
