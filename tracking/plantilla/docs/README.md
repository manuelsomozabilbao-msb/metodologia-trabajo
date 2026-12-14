# Documentation

How this project keeps its knowledge and its pending work: where each kind of document lives,
what to fill in for every piece of new work, and what CI checks. If a document fits no row
below, raise it rather than inventing a folder.

| Folder | Holds | Written | Changes when |
|---|---|---|---|
| [`architecture/`](architecture/) | How the system is built and why, and [`decisions/`](architecture/decisions/README.md) (ADRs) | By hand; the ADR index is **generated** | The system changes; a decision is taken |
| `contracts/` *(create when first needed)* | Interfaces with other systems, filed by ownership: `provided/` (we own it), `shared/` (co-owned), `consumed/` (a third party owns it) | Generated from code where possible | The contract changes |
| `guides/` *(create when first needed)* | How-tos for developers | By hand | The workflow changes |
| `operations/` *(create when first needed)* | Running the system: deploy, infrastructure, CI/CD, accounts | By hand | Infrastructure changes |
| `reference/` *(create when first needed)* | Look-up material and background analyses | Generated where possible | Rarely |
| `specs/` *(created by the spec-plan workflow)* | Plans and specs being built. Working material, deleted when closed | From the spec-plan templates | While a plan or spec is open |
| [`tracking/`](tracking/) | Pending work and its status: [`OPEN_TOPICS`](tracking/OPEN_TOPICS.md) (decisions `T-n`), [`FOLLOW_UPS`](tracking/FOLLOW_UPS.md) (actions `F-n`), [`SPECS`](tracking/SPECS.md) (plans `P-n` and specs `S-n`) | By hand | Every working session |
| [`archive/`](archive/README.md) | Superseded documents kept for history | Frozen | Never |

Outside `docs/`: `README.md` (entry point), `CLAUDE.md` (agent instructions, routing only).

## New work

Every change, whoever makes it (a person, an agent in a worktree, a delegated agent), goes
through the same questions. Most changes answer "no" to all of them and touch no document.

| Question | If yes |
|---|---|
| Does it need defining before it can be built (several pieces, unclear scope, or it will be delegated)? | Run the **spec-plan** workflow: a plan `P-n` and/or specs `S-n` in [`tracking/SPECS.md`](tracking/SPECS.md), files in `docs/specs/` |
| Does it raise a decision nobody can take right now? | A `T-n` in [`tracking/OPEN_TOPICS.md`](tracking/OPEN_TOPICS.md) |
| Does it take a decision with system-wide impact? | An ADR from [`template.md`](architecture/decisions/template.md), then `python scripts/docs/generate.py` |
| Does it change how the system is built, run or deployed? | The matching page in `architecture/`, `operations/` or `guides/` |
| Does it leave something to do that waits on someone else? | An `F-n` in [`tracking/FOLLOW_UPS.md`](tracking/FOLLOW_UPS.md) |

A task's own notes (a conversation, a scratch file) are not documentation: what must
outlive the task moves here before the task is closed.

### Plans and specs

Used only when the work needs defining; a well-understood feature in a project whose
architecture and CI are already documented goes straight to code.

1. **Need** — the prompt or task, quoted verbatim.
2. **Plan** (`P-n`, `DRAFT`) — when the need has several deliverable pieces: one spec per
   piece, with their order and dependencies. A single piece is just a spec.
3. **Spec** (`S-n`, `DRAFT`) — goal, out of scope, acceptance criteria (each with the command
   or test that checks it). Decisions it cannot take become `T-n`, linked.
4. **Review** (`APPROVED`) — a human approves; then each spec gets its implementation steps.
5. **Build** (`IN PROGRESS`) — on a branch or worktree (the branch or PR cites `S-n`), or
   delegated. The spec's out of scope is binding.
6. **Verify** (`VERIFIED`) — every criterion checked and recorded in the spec.
7. **Close** (`CLOSED`) — lasting knowledge moves to `architecture/`, `guides/` or
   `operations/`; decisions to ADRs, still-open ones to `T-n`; what waits on someone to `F-n`.
   The spec file is deleted and its entry becomes one line under *Done*. When its last spec
   closes, the plan's folder is deleted the same way.

Specs from other tools (SpecKit's `.specify/`, OpenSpec's `openspec/changes/`) close the same
way as step 7.

## Continuous integration

The `docs:check` job (from `ci/`) runs on every push and merge request and fails when:

| Check | Command | Fails when |
|---|---|---|
| Generated docs | `python scripts/docs/generate.py --check` | A generated region (e.g. the ADR index) is stale |
| Links and paths | `tests/docs/test_doc_links.py` | A relative link or a backticked repo path points nowhere |
| Tracking IDs | `tests/docs/test_tracking_ids.py` | A `T`/`F` ID is reused, "next free ID" is wrong, or an open `T` has an `F` twin |
| Plans and specs | `tests/docs/test_specs.py` | `SPECS.md` and `docs/specs/` disagree: missing or orphan files, bad status, wrong folder, reused ID |

Locally, after editing any maintained document: `python -m pytest -q tests/docs`. Tracking
changes travel in the merge request of the work that justifies them, so the history of a
decision or a spec is the history of the code.

Other workflow: `.github/workflows/borrar-rama-delegada.yml` deletes the branch of a delegated
PR (`delegada/…`) closed without merging, because cloud sessions cannot delete branches; merged
branches are already deleted by GitHub.

## Keeping docs current

| When… | Update |
|---|---|
| A working session starts | Skim [`tracking/`](tracking/): open specs, decisions and follow-ups |
| A `T-n` is decided | ADR with `Graduates from: T-n`; the T becomes one line under *Decided* |
| An `F-n` is done | One line under *Done* with the commit or MR |
| A plan or spec changes status | Its entry in [`tracking/SPECS.md`](tracking/SPECS.md), never the spec file |
| Before a release | Review `FOLLOW_UPS.md` and `SPECS.md` |
| An ADR header changes or a new ADR is added | `python scripts/docs/generate.py` (CI fails otherwise) |

## Rules

1. **State lives only in `tracking/`.** Every other document describes what *is*; what is
   pending, in progress or deployed where is a tracking entry, not a section elsewhere. Never
   hand-type state that a command can compute (counts, versions, "N commits behind").
2. **One fact, one place.** Link to it; never copy it.
3. **Generate what can be generated.** If a document restates code, config or other documents'
   headers, it is produced by `scripts/docs/generate.py` and covered by `--check` in CI.
   Generated files say so in their header and are never edited by hand.
4. **A decision is a `T`, an action is an `F` — never both.** An open decision does not get an
   `F` twin; the actions it needs are filed only once it is decided.
5. **IDs are never reused.** `T-n`, `F-n`, `P-n`, `S-n` and `ADR-NNNN` are permanent; closed
   entries keep their ID as a one-line record. The tests in `tests/docs/` enforce it.
6. **Working material dies when the work closes.** Specs and task notes are deleted (git keeps
   them) once what must last has moved to its document; superseded documents with historical
   value go to `archive/` with a row in its index.
7. **Links must resolve.** `tests/docs/test_doc_links.py` checks every relative link and every
   backticked repo path outside the historical documents (`archive/`, `tracking/`, `specs/`,
   ADRs, changelogs).
