# P-n — Title: what is possible once the whole plan is done

<!--
Lives at docs/specs/P-n-<name>/plan.md; its specs are S-n-<name>.md files in the same folder.
The status lives ONLY in docs/tracking/SPECS.md. Keep it to about one page.
-->

**Tracking:** [SPECS.md](../../tracking/SPECS.md) · **Tracker:** —

## Need

> The prompt or task exactly as it was asked, quoted verbatim. It is the reference for checking,
> at the end, that the plan answered what was asked.

## Goal

Two or three sentences: what changes for whom, and why now.

## Out of scope

- What this plan deliberately does **not** cover.

## Breakdown

One spec per piece that can be built, reviewed and merged on its own. Order matters: a spec
starts only when what it depends on is `VERIFIED`.

| Spec | File | Covers | Depends on |
|---|---|---|---|
| S-n | `S-n-name.md` (this folder) | … | — |

## Done when

The plan closes when every spec above is `CLOSED` and these hold end to end:

- … (command, test or manual check across specs)

## Open decisions

- — (`T-n` in [OPEN_TOPICS.md](../../tracking/OPEN_TOPICS.md), linked, not resolved here)
