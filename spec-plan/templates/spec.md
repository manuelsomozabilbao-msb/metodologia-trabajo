# S-n — Title: what the user can do once this is done

<!--
Lives at docs/specs/P-n-<name>/S-n-<name>.md (inside its plan) or docs/specs/S-n-<name>.md
(no plan). The status lives ONLY in docs/tracking/SPECS.md. About one page: if it grows, split.
Links below assume the spec is inside a plan folder. Without a plan: replace the Plan link
with —, and change every "../../tracking/" to "../tracking/".
-->

**Tracking:** [SPECS.md](../../tracking/SPECS.md) · **Plan:** [P-n](plan.md) or — · **Branch / MR:** — · **Tracker:** —

## Need

> Verbatim, if this spec has no plan. Inside a plan: one line on which part of the plan's need
> this spec answers.

## Goal

Two or three sentences: what changes for whom.

## Out of scope

- What this spec deliberately does **not** do, so nobody (human or agent) adds it on the way.
  Binding during implementation.

## Acceptance criteria

Each criterion is observable and says how it is checked. An agent must be able to run the
check without asking.

| # | Criterion | Checked by |
|---|---|---|
| AC-1 | Given …, when …, then … | `command`, test name, or "manual: what to look at" |

## Open decisions

- — (`T-n` in [OPEN_TOPICS.md](../../tracking/OPEN_TOPICS.md); the spec cannot be `APPROVED`
  while one blocks it)

## Implementation steps

Added after approval. Each step names the criteria it serves; a criterion no step serves is a
gap.

1. … → AC-1

## Verification

Filled before moving to `VERIFIED`: one line per criterion with the result and where it ran
(local, pipeline URL, judge).

- AC-1 — …

## On close

Filled when closing: where each lasting piece went (doc page, ADR, `T-n`, `F-n`).

- …
