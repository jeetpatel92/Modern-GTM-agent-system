# Synthesising the five pillar reports into one GTM review

Used by `/gtm` (main conversation) and the `gtm-conductor` agent. The founder reads one page,
not five reports. The point is a decision: what to do this week, in what order, and what needs
their yes.

## Find the constraint

The pillars feed each other (see the flows table in `playbook.md`), so the weakest upstream play
caps everything downstream. Examples of the reasoning to apply:
- Outbound volume means nothing if SO4 deliverability is failing: fix the domain first.
- Paid audiences are useless until RO3 scoring has enough fit-scored accounts.
- Founder content without FC2 sourcing drifts generic, and AV1 pages lose their best questions.
- AI visibility work is wasted if AI crawlers are blocked at the server.
Name the one or two constraints explicitly and put their fixes first, even when a later pillar
has flashier opportunities.

## Rank moves

Score each candidate move from the pillar reports: impact (1 to 5, effect on pipeline in 90
days) × confidence (1 to 3, evidence strength) ÷ founder minutes needed (bucketed 1 = under 15,
2 = under 60, 3 = more). Respect the profile's quarter priorities when scores tie. Never rank a
move that breaks a guardrail.

## Review format (write to `<gtm_dir>/outputs/gtm-review-YYYY-MM-DD.md`)

```
# GTM review · <company> · <date>

**Maturity <overall>%** · AI visibility x% · Outbound x% · Founder content x% · Paid x% · RevOps x%
(0 none, 1 manual, 2 systemised, 3 automated and measured; evidence in the scorecard)

## The constraint
One paragraph: what is capping pipeline right now and why, with the evidence.

## This week (in order)
1. Move · pillar · owner (agent or founder) · founder minutes · why it is first
... (5 to 7 moves)

## Needs your yes
Numbered list, each one line with the file path holding the exact text or change. Grouped by
channel so the founder can approve in one sitting.

## 25 plays at a glance
Table: play, level, one line evidence, next step.

## Blocked
Each blocker with the single smallest step that clears it.

## Spotted outside GTM
One line per `out_of_lane` handoff addressed to the founder. No analysis here; it is a
pointer so nothing is lost, not part of the plan.

## 30 / 60 / 90
Three lines: what maturity level each pillar should reach, and the metric that proves it.
```

After writing, run `gtm.py run log --agent gtm-conductor --mode <mode> --summary "<one line>"`.
If the review is meant for anyone besides the founder, offer to publish it as an Artifact.
