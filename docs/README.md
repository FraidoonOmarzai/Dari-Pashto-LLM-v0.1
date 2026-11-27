# Documentation: Dari-Pashto-LLM-v0.1

All project documents live here, in Markdown, next to the code. This is how AI labs and large engineering teams keep documents: versioned in Git, changed through pull requests, and reviewed like code.

## Document map

| # | Document | What it answers | Type | Status |
| --- | --- | --- | --- | --- |
| 01 | [Product requirements (PRD)](01-prd.md) | What real problem we solve, for whom, and how we know it worked | Frozen after approval | Approved |
| 02 | [Project charter](02-project-charter.md) | Scope, schedule, roles, budget, gates, change control, approval | Frozen after approval | Approved |
| 03 | [Technical design doc](03-technical-design.md) | How it is built and why, with alternatives | Frozen after review; ADRs record later changes | Draft |
| 04 | [Data plan](04-data-plan.md) | Datasets, sources, licences, annotation, quality, privacy | Living until data freeze (10 Dec) | Draft |
| 05 | [Evaluation plan](05-evaluation-plan.md) | Metrics, test sets, baselines, blind rating, launch bar | Frozen before training starts (11 Dec) | Draft |
| 06 | [Responsible AI and safety](06-responsible-ai-safety.md) | Harms, red-teaming, mitigations, intended use | Living until launch | Draft |
| 07 | [Launch checklist](07-launch-checklist.md) | Everything that must be true before publishing | Completed at launch review | Draft |
| 08 | [Operations runbook](08-operations-runbook.md) | How the demo runs, issue handling, takedown | Living | Draft |
| 09 | [Close-out and retrospective](09-close-out.md) | Results vs plan, lessons, handover | Written at close | Template |
| — | [Registers](registers/) | Risks, licences, decisions (CSV) | Living, updated weekly | Active |
| — | [ADRs](adr/) | Individual technical decisions | Append-only | Active |
| — | [Status reports](status/) | Weekly progress | One per week | Active |
| — | [Change requests](changes/) | Changes to scope, budget, dates | As needed | Template |
| — | [Guides](guides/) | Writing, rating and red-teaming instructions | Living | Active |

**Related plans:** [phase guides](../developments/PHASES/) (step-by-step work per phase) · [AfghanEval v1.0 plan](../developments/RESEARCH/AFGHANEVAL_V1_PLAN.md) (research benchmark, from Jan 2027).

## Three kinds of document, three update rules

1. **Frozen documents** (PRD, charter, design doc, evaluation plan). Written, reviewed and approved once. After approval you do **not** rewrite them. If something changes, you write an ADR (technical) or a change request (scope, budget, dates), link it from the document's change log, and bump the version (1.0 → 1.1). This keeps an honest record of what was planned versus what happened.
2. **Living documents** (data plan until data freeze, safety doc, runbook, registers). Updated whenever reality changes. Every change goes through a commit with a clear message, and the "Last updated" line changes.
3. **Append-only records** (ADRs, decisions, status reports, change requests). Never edited after merge except to change status (e.g. "Accepted" → "Superseded by ADR-007"). New information means a new file or a new row.

## How a document change is made

1. Create a branch: `docs/<short-name>`.
2. Edit the Markdown. Update the header (Status, Version, Last updated) and the change log at the bottom.
3. Open a pull request using the template. The PR description says what changed and why.
4. Reviewer approves (sponsor for PRD and charter; a technical reviewer or the lead for the rest).
5. Merge. For an approval, also add a row to `registers/decisions.csv`.

## Status values

`Draft` → `In review` → `Approved` → (`Superseded` when replaced). Closed projects mark everything `Final`.

## Header used on every document

```
> **Status:** Draft · **Owner:** Name · **Reviewers:** Names · **Version:** 1.0 · **Last updated:** YYYY-MM-DD
```

Every document ends with a **Change log** table: version, date, author, change.
