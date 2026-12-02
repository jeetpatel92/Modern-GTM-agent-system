# Scoring: fit, intent, segments, content quality

`gtm.py score` does the arithmetic. Agents supply the judgement: a **fit** score per account
(this rubric) and **signals** as they happen. Intent decays on its own.

## Fit (0 to 100), set once per account, revisited when facts change

Score against the active profile's ICP, not a generic one. Write the reason in `--fit-notes`
(one line, the evidence, e.g. "US, 80 staff B2B SaaS, CEO reachable, absent from ChatGPT for 3 category prompts").

| Factor | Points | Full points when |
|---|---|---|
| Market | 0 to 20 | in an active ICP market (0 if a paused or unserved market) |
| Size and tier match | 0 to 20 | employees and revenue inside the profile's Tier A or Tier B band |
| Industry | 0 to 15 | listed in the profile's business types for that tier |
| Decision maker reachable | 0 to 20 | an executive buyer title is identified with a verified channel |
| Pain evidence | 0 to 25 | something you checked shows the problem the offer solves (missing from AI answers, GPTBot blocked, flat organic, dated site, no booking flow, review drop, CRM chaos) |

Disqualifiers set fit to 0 and status to `dnc`: competitor, student or job seeker, outside every
market served, explicit opt out, legal or reputational risk, scam patterns.

Do not inflate fit to make a list look better. A 60 that is true beats an 80 that is hopeful,
because the thresholds decide where founder hours go.

## Intent (0 to 100), computed from signals

Each signal adds its weight, halving every half-life (days). Capped 0 to 100. Weights and
half-lives live in `gtm.py` (`SIGNALS`) and can be overridden per profile in `gtm/settings.json`:

```json
{"thresholds": {"fit_hot": 70, "intent_hot": 50, "fit_qualify": 40},
 "signals": {"site_visit": {"weight": 15, "half_life": 7}}}
```

Log a signal only when it actually happened and you can name the source. Never log a guessed
or inferred signal; if unsure, put it in fit notes instead.

## Segments and what happens next

| Segment | Rule | Next plays |
|---|---|---|
| hot | fit ≥ 70 and intent ≥ 50 | multichannel sequence now, founder comment or DM, retarget, same-day brief |
| nurture | fit ≥ 70, intent < 50 | ad audience, engage their posts, answer their buyer questions |
| qualify | fit 40 to 69 and intent ≥ 50 | research, then re-score fit |
| in_deal | status open_deal | founder follow-up only; no automated sequences |
| customer | status customer | expansion, referral, case study (with permission) |
| excluded | status dnc or competitor | never contacted |
| cold | everything else | nothing this week |

Tune thresholds from outcomes, not taste: when gtm-revops sees meeting rates by segment, it may
propose new thresholds in `settings.json` and say why.

## Content quality score (FC3), 0 to 10, every draft

| Check | Points |
|---|---|
| Sounds like the founder (voice guide, first person, plain words) | 3 |
| Specific: a real number, example or story the founder can stand behind | 2 |
| One idea, hook in the first line, no throat clearing | 2 |
| Useful to the buyer even if they never hire you | 2 |
| Passes the profile's copy rules (e.g. no hyphens or dashes, no banned phrases) | 1 |

Below 7 means rewrite before showing the founder. A copy rule failure caps the score at 5
regardless of the rest.

## Outreach message check (SO5), pass or fail

Personal reason in the first line that is true and checkable · one ask · under 90 words for
email openers · no fake familiarity ("loved your post" when you did not read it) · sender
identity and unsubscribe present for email · passes copy rules · no claims outside the proof list.
