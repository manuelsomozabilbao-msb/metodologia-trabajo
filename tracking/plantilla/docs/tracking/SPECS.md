# Plans and specs

Status of every **plan** (`P-n`) and **spec** (`S-n`) that is not finished yet. Most work needs
neither: they are used only when a need has to be defined before it is built (see *New work* in
[`../README.md`](../README.md)). A plan breaks a need into specs; a spec has a goal, an
out-of-scope list and checkable acceptance criteria. Their content is working material in
`docs/specs/`; their **status lives only here**. When everything is implemented the files are
deleted and this file keeps the record.

**Review trigger:** at the start of every working session while an entry is open, and before
delegating any task.

## Lifecycle

| Status | Plan `P-n` | Spec `S-n` |
|---|---|---|
| `DRAFT` | Need broken into specs, not yet reviewed | Goal, out of scope and criteria written, not yet reviewed |
| `APPROVED` | The breakdown is agreed | Criteria agreed and implementation steps added |
| `IN PROGRESS` | At least one of its specs is being built | Being built (branch, worktree or delegated agent) |
| `VERIFIED` | — | Every acceptance criterion checked and recorded in the spec |
| `CLOSED` | All its specs closed; folder deleted | Lasting knowledge moved out; file deleted |
| `DROPPED` | Abandoned, with the reason | Abandoned, with the reason |

`CLOSED` and `DROPPED` entries move to *Done* as one line.

## Entry rules

- An open entry is a `### P-n — Title` or `### S-n — Title` heading, one metadata line and at
  most ~3 lines. The detail is in the files, never here.
- Plan metadata: `**Status:** \`…\` · **File:** link · **Owner:** · **Tracker:**`.
- Spec metadata: `**Status:** \`…\` · **Plan:** P-n or — · **File:** link · **Owner:** ·
  **Branch / MR:** · **Tracker:**`.
- Files: an open plan is the folder `docs/specs/P-n-<name>/` with `plan.md`; its specs are
  `S-n-<name>.md` inside it. A spec with no plan is `docs/specs/S-n-<name>.md`. Closed and
  dropped entries leave no file. `tests/docs/test_specs.py` enforces all of this.
- **IDs are never reused** — next free ID: **P-1** · next free ID: **S-1**.

## Open

## Done

<!-- - **S-n** — Title · `CLOSED` · YYYY-MM-DD · MR !n -->
<!-- - **P-n** — Title · `CLOSED` · YYYY-MM-DD · specs S-a…S-b -->
