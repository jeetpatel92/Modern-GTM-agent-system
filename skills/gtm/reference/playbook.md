# The Modern GTM Playbook: 25 plays, 5 pillars

How B2B companies get found and get pipeline. Each pillar is owned by one agent; each play
has a maturity level the agent sets in the scorecard (`gtm.py scorecard set <ID> <0-3>`).

| Level | Meaning | Test |
|---|---|---|
| 0 | not started | nothing exists |
| 1 | manual / ad hoc | it happened at least once, by hand |
| 2 | systemised | a written SOP, skill, template or config makes it repeatable |
| 3 | automated and measured | it runs on a schedule or trigger AND a number proves it works |

Publishable drafts sit in ```copy blocks so `gtm.py lint` checks only them.

Evidence must be something you looked at this run (a file, an API response, a URL, a CRM count),
not something remembered. If you could not check, say "unverified" and score conservatively.

Contents: [AV AI search visibility](#av) · [SO Signal-based outbound](#so) ·
[FC Founder and employee content](#fc) · [PA Paid ads](#pa) · [RO RevOps](#ro) ·
[Cross-pillar flows](#flows)

---

<a id="av"></a>
## AV · AI search visibility  (agent: gtm-ai-visibility)

Buyers now ask ChatGPT, Perplexity, Gemini and Google AI Mode for a shortlist before they ever
visit a site. If you are not in the answer you are not on the shortlist. These plays make the
company the cited, named answer to the questions its buyers actually ask.

### AV1 Buyer-question pages, answer first
- **Why:** AI engines lift self-contained passages. A page that answers in the first 40 to 60 words gets quoted; a page that warms up for 300 words does not.
- **Level 3:** a maintained question bank (from sales calls, inbound forms, People Also Ask, AI prompt tracking) mapped to pages; every page opens with a direct answer block, has question-shaped H2s, 134 to 167 word citable passages, and is tracked for citations.
- **Assess:** sample the top 10 pages by impressions (SEO Gets `get_site_performance` or Ahrefs `gsc-pages`); check the opening paragraph and H2s; check whether a question bank exists in the profile folder.
- **Execute:** `anthropic-skills:ai-seo`, `seo-geo`, `seo-content-brief`, `seo-page`, `anthropic-skills:content-production`, `seo-cluster` for the question map; subagents `seo-geo`, `seo-content`, `seo-sxo`.
- **KPI:** pages with answer-first blocks; AI citations per page; non-branded clicks.

### AV2 Best-of and comparison pages
- **Why:** "best X for Y" and "X vs Y" prompts are where AI answers name vendors. Honest comparison pages are the most cited page type in those answers.
- **Level 3:** a comparison and alternatives hub with fair, sourced tables, refreshed quarterly, including the category's "best of" list where the company genuinely belongs.
- **Assess:** search the sitemap for vs / alternative / best pages; run 5 category prompts and record who gets named.
- **Execute:** `seo-competitor-pages`, `anthropic-skills:competitor-alternatives`, `startup-competitors`, `marketing:competitive-brief`, `anthropic-skills:programmatic-seo` (only with real data per page).
- **Rule:** never trash a competitor and never invent their pricing or features; cite their own pages with a check date.
- **KPI:** comparison pages live; share of "best" prompts where the company is named.

### AV3 Named author and schema on every page
- **Why:** engines weigh who said it. A named, verifiable author with a Person entity, plus Organization, Article, FAQ and Service schema, turns a page into an entity the model can trust and attribute.
- **Level 3:** every indexable page carries valid JSON-LD (Organization with sameAs, Person author with sameAs to real profiles, Article or Service, Breadcrumb, FAQ where real); validated on every deploy.
- **Assess:** fetch 5 representative URLs and parse JSON-LD; check the author byline and sameAs links resolve.
- **Execute:** `seo-schema`, `anthropic-skills:schema-markup`, `seo-technical`; subagent `seo-schema`.
- **KPI:** schema coverage % with zero validation errors.

### AV4 Mentions on LinkedIn, Reddit, G2
- **Why:** models learn who matters from what third parties say. Unlinked brand mentions on Reddit, LinkedIn, review sites and directories move AI answers more than backlinks do.
- **Level 3:** a weekly mention cadence (founder posts, helpful Reddit answers with honest disclosure, directory and review profiles complete, review asks after every win) and a mention count trend.
- **Assess:** Ahrefs `brand-radar-mentions-overview` and `brand-radar-cited-domains`; check Clutch, G2, GoodFirms, Google Business Profile listings; check Reddit log in the profile's systems.
- **Execute:** `reddit-daily` (founder posts, never sockpuppets), `linkedin-daily`, `seo-backlinks`, `seo-local` (GBP), `brand`; hand founder posting to gtm-founder-content.
- **KPI:** monthly third-party mentions; review count and rating; directories complete.

### AV5 Share of voice tracking
- **Why:** you cannot manage what you do not measure. Share of voice across a fixed prompt set is the AI-era rank tracker.
- **Level 3:** a fixed prompt set per market and tier, tracked weekly across ChatGPT, Perplexity, Gemini, AI Overviews and Copilot, with competitor SoV and a trend line in the dashboard.
- **Assess:** Ahrefs `management-brand-radar-prompts` and `brand-radar-sov-overview`; HubSpot `get_aeo_metrics` / `manage_aeo_prompts`; SEO Gets for branded vs non-branded split.
- **Execute:** `seo-geo`, `seo-profound` (if keys exist), `anthropic-skills:ai-seo`; log every gap found as `ai_visibility_gap` signal only for prospect accounts audited, not for the company itself.
- **KPI:** SoV % per engine; prompts won; competitor SoV delta.

---

<a id="so"></a>
## SO · Signal-based outbound  (agent: gtm-signal-outbound)

Cold volume is dead; relevance is the deliverability strategy. Reach the right account when
something just changed, with a verified address, from healthy infrastructure, across channels.

### SO1 Signals: site visits, job changes
- **Why:** timing beats copy. An account that visited pricing yesterday, hired a new CEO, opened a second location or posted an SEO job is 5 to 10 times more likely to reply.
- **Level 3:** signal sources wired (website visitor identification, job change and hiring alerts, funding, Tier A local triggers), each landing as a `gtm.py signal add` with a source, scored daily.
- **Assess:** is Apollo website visitor tracking installed (`apollo_website_visitor_domain_tracker_index`, free; tags often load via Tag Manager so check the tracker, not the page HTML)? any job change or hiring feeds? any signals in `state/signals.jsonl` in the last 14 days?
- **Execute:** Apollo `apollo_website_visitors_domain_aggregates`, `apollo_organizations_job_postings`, `apollo_mixed_people_api_search` (recent job change filters), HubSpot `search_intent_signals`, GA4 (via `seo-google`), `sales:deal-signals`; Tier A: `anthropic-skills:google-maps-list-builder` for new openings and review drops.
- **KPI:** signals per week; % of sequences started from a signal.

### SO2 ICP, TAM list, waterfall enrichment
- **Why:** every downstream metric is capped by list quality. Know the total addressable list, tier it, and enrich through more than one source.
- **Level 3:** ICP written per market and tier; a TAM count per segment; a waterfall (source A, then B, then C) that fills email, phone and LinkedIn; a list quality score before any send.
- **Assess:** ICP doc in the profile; TAM counts (Apollo people search is free; company search, job postings and visitor lookups cost 1 credit each); enrichment sources configured.
- **Execute:** `anthropic-skills:icp-onboarding`, `anthropic-skills:icp-prompt-builder`, `apollo:prospect`, `apollo:enrich-lead`, `anthropic-skills:blitz-list-builder`, `anthropic-skills:prospeo-search-api`, `anthropic-skills:google-maps-list-builder` (Tier A), `anthropic-skills:list-quality-scorecard`, `anthropic-skills:disco-like` (lookalikes), `sales:account-research`.
- **KPI:** TAM per segment; enrichment fill rate; list quality score.

### SO3 Verified emails and mobiles
- **Why:** a "verified" flag from a data vendor is a guess. Every address must pass an independent verifier before it is sent to, or the domain pays for it.
- **Level 3:** independent verification gate on every address (keep only `ok`, drop catch-all and unknown), mobiles sourced for Tier A and hot accounts, results logged.
- **Assess:** verifier configured and used in the enrollment path; recent bounce data.
- **Execute:** the profile's verifier (e.g. MillionVerifier), `apollo:enrich-lead` for mobiles (credit cost, ask first), `anthropic-skills:email-deliverability-audit`.
- **KPI:** verified rate; bounce rate on verified sends.

### SO4 Domains, warm-up, bounce under 2%
- **Why:** sending cold mail from the primary domain risks the domain every client and invoice depends on. Secondary domains, authenticated and warmed, protect it.
- **Level 3:** 2 or more secondary sending domains with SPF, DKIM, DMARC and custom tracking; inboxes warmed 3 or more weeks; under 30 sends per inbox per day; bounce under 2% and spam complaints under 0.1% monitored weekly; auto-pause on spikes.
- **Assess:** DNS lookups (`dig TXT`, `dig TXT _dmarc.`) on the sending domain; Apollo sequence stats (`apollo_emailer_campaigns_show`); which domain sends.
- **Execute:** `anthropic-skills:email-deliverability-audit`, `anthropic-skills:deliverability-test-public`, `anthropic-skills:deliverability-incident-response`, `anthropic-skills:spam-word-checker`, `anthropic-skills:smartlead-*` if Smartlead is the sender.
- **Rule:** buying domains or mailboxes (`apollo_domain_purchase_*`, `apollo_email_account_purchase_*`) spends money: recommend, never execute.
- **KPI:** bounce %, spam complaint %, inbox placement %.

### SO5 Email, LinkedIn, calls in sequence
- **Why:** one channel gets ignored; three coordinated channels get answered. The LinkedIn touch makes the email familiar; the call converts the warm reply.
- **Level 3:** one sequence per segment that interleaves email, LinkedIn connect and message, and a call step for hot or Tier A accounts; stops on any reply on any channel; CRM shows every touch.
- **Assess:** current sequences (`apollo_emailer_campaigns_search`), LinkedIn system config, whether a reply on one channel stops the others.
- **Execute:** `apollo:sequence-load`, `anthropic-skills:cold-email`, `anthropic-skills:email-sequence`, `marketing:email-sequence`, `sales:draft-outreach`, `anthropic-skills:personalization-subagent-pattern`, `linkedin-daily`, `sales:call-prep`, `anthropic-skills:positive-reply-scoring`, `sales:handle-objection`.
- **KPI:** reply rate, positive reply rate, meetings per 100 accounts.

---

<a id="fc"></a>
## FC · Founder and employee content  (agent: gtm-founder-content)

People buy from people. The founder's own voice, built from real sales conversations,
compounds into trust, AI mentions, and a pool of warm engagers for outbound.

### FC1 Founder and employee posts
- **Why:** founder posts get several times the reach of company pages, and every post is a mention models can learn from.
- **Level 3:** a content engine (pillars, weekly calendar, 3 or more posts a week on LinkedIn, repurposed to X and Instagram), drafts ready before the week starts, performance logged.
- **Assess:** posting cadence in the last 30 days (Ahrefs `social-media-posts` if the profile is tracked, or the content folders); existing calendars.
- **Execute:** `personal-brand-architect`, `anthropic-skills:social-content`, `anthropic-skills:content-creator`, `anthropic-skills:social-media-manager`, `anthropic-skills:x-twitter-growth`, `marketing:content-creation`, `design` / `banner-design` / `slides` for carousels, `adobe-for-creativity:adobe-create-social-variations`.
- **KPI:** posts per week; engagement rate; profile visits; inbound DMs.

### FC2 Sourced from sales calls
- **Why:** the best posts answer the exact objection a buyer raised on Tuesday. Mining calls, replies and inbound forms keeps content specific and true.
- **Level 3:** every call, reply and inbound form is mined weekly for questions, objections and phrases; each becomes a post idea and an AV1 question.
- **Assess:** call recordings or notes available (Apollo `apollo_conversations_search`, Gmail threads, inquiry ledgers, Notion deal notes).
- **Execute:** `sales:call-summary`, `sales:customer-voice`, `brand-voice:conversation-analysis` (agent), Gmail search, `apollo_conversations_get_transcript`.
- **Rule:** never name a prospect or client, or quote them, without written permission. Turn specifics into patterns.
- **KPI:** % of posts sourced from a real conversation.

### FC3 Founder voice, scored for quality
- **Why:** generic AI copy is ignored and erodes trust. A scored voice gate keeps every post sounding like the founder.
- **Level 3:** a written voice guide with examples, an automated check (the profile's copy rules, e.g. no hyphens), and a 0 to 10 quality score on every draft before it is shown to the founder.
- **Assess:** voice guide exists; drafts from the last month pass the rules.
- **Execute:** `brand-voice:brand-voice-enforcement`, `brand-voice:quality-assurance` (agent), `anthropic-skills:content-humanizer`, `anthropic-skills:humanizer`, `anthropic-skills:copy-editing`, `brand-voice:generate-guidelines` if no guide exists. Use the rubric in `scoring.md`.
- **KPI:** average draft score; edits needed per draft.

### FC4 Comments and DMs on target accounts
- **Why:** a thoughtful comment on a target buyer's post is the warmest possible first touch. It turns a cold sequence into a familiar name.
- **Level 3:** a daily list of target account posts (hot and nurture segments), 5 to 10 comment drafts, DMs only after a genuine exchange, all logged.
- **Assess:** LinkedIn system config and logs; Notion LinkedIn Status counts.
- **Execute:** `linkedin-daily`, `reddit-daily`, `sales:draft-outreach`; the founder posts every comment personally.
- **KPI:** comments per week on target accounts; replies; conversations started.

### FC5 Engagers enriched, routed to outbound
- **Why:** people who react to the founder's posts are self-selected interest. Capture, score and route them instead of letting them scroll away.
- **Level 3:** engagers on every post captured weekly, matched to ICP, enriched, logged as `content_engagement` signals, and the fit ones handed to gtm-signal-outbound.
- **Assess:** any engager capture process; signals of type content_engagement or comment.
- **Execute:** `anthropic-skills:competitor-engagers` (also mines competitor and category posts), `apollo:enrich-lead`, `gtm.py signal add`, `gtm.py handoff add --to gtm-signal-outbound`.
- **KPI:** engagers captured; % ICP fit; meetings from engagers.

---

<a id="pa"></a>
## PA · Paid ads  (agent: gtm-paid-ads)

Account-based paid media: spend only on accounts already scored, retarget the ones showing
intent, and amplify what the founder already proved works organically.

### PA1 Scored accounts as ad audiences
- **Why:** paying to reach the whole market wastes money; paying to stay in front of 300 to 2,000 scored accounts makes every other channel convert better.
- **Level 3:** a weekly refresh of company list audiences from `gtm.py audience` (hot and nurture; in-deal accounts only with founder opt in), uploaded to LinkedIn Matched Audiences and Google, sized above platform minimums (LinkedIn: 300 matched members).
- **Assess:** scored accounts count; audience files; platform audiences (ask the founder; no API access is assumed).
- **Execute:** `gtm.py audience`, `sales:account-tiering`, `anthropic-skills:paid-ads`.
- **KPI:** audience match rate; reach within target accounts.

### PA2 Site visitors matched to accounts
- **Why:** anonymous traffic hides your hottest accounts. Matching visits to companies both feeds outbound (SO1) and builds retargeting pools.
- **Level 3:** reverse IP visitor identification live, visits logged as signals, pricing page visitors flagged daily.
- **Assess:** Apollo visitor tracker status; GA4 and GTM present.
- **Execute:** Apollo `apollo_website_visitor_domain_tracker_*` (installing a script on the site is a production change: stage it for the founder), `anthropic-skills:analytics-tracking`.
- **KPI:** identified companies per week; % ICP fit.

### PA3 Retargeting in sync, both platforms
- **Why:** the same proof story on LinkedIn and Google, in sequence, beats two disconnected campaigns.
- **Level 3:** matching retargeting on LinkedIn and Google (or Meta for Tier A), message sequenced by funnel stage, frequency capped, refreshed before fatigue.
- **Assess:** tags installed (LinkedIn Insight Tag, Google Ads tag via GTM); campaigns live.
- **Execute:** `anthropic-skills:paid-ads`, `anthropic-skills:ad-creative`, `anthropic-skills:campaign-copywriting`, `banner-design`, `design`, `adobe-for-creativity:adobe-resize-photos-and-videos`.
- **KPI:** retargeting CTR, frequency, cost per qualified visit.

### PA4 Thought Leader Ads on founder posts
- **Why:** promoting a founder post that already proved itself organically is the cheapest, most trusted ad unit on LinkedIn.
- **Level 3:** weekly pick of the top organic post by engagement rate, boosted to the scored audience with a small fixed budget, results logged.
- **Assess:** post performance data; any boosted posts.
- **Execute:** read gtm-founder-content's top posts (handoff kind `top_post`), `anthropic-skills:social-media-analyzer`, `anthropic-skills:paid-ads`.
- **KPI:** cost per engagement vs feed ads; profile visits from target accounts.

### PA5 Ad engagement back to the CRM
- **Why:** if ad engagement never reaches the CRM, paid looks like a cost centre and hot accounts stay invisible.
- **Level 3:** ad engagement by company synced weekly into CRM as `ad_engagement` signals, attributed in the dashboard.
- **Assess:** any ad reporting export; CRM fields for ad touches.
- **Execute:** `anthropic-skills:campaign-analytics`, `marketing:performance-report`, `gtm.py signal add --type ad_engagement`, hand to gtm-revops.
- **KPI:** pipeline influenced by ads; cost per opportunity.

---

<a id="ro"></a>
## RO · RevOps  (agent: gtm-revops)

The backbone. One clean record of every account, a signal layer, scoring, routing, and
dashboards that tell the founder what to do today.

### RO1 Data foundation: one clean CRM
- **Why:** every agent reads and writes the CRM. Duplicates, missing emails and stale stages make every other play misfire.
- **Level 3:** one system of record, dedupe rules, required fields, weekly hygiene report, all other tools syncing into it.
- **Assess:** count records, duplicates, missing fields, stale deals (Notion `notion-query-data-sources`, HubSpot `search_crm_objects`).
- **Execute:** `sales:crm-hygiene-check`, `data:validate-data`, `data:explore-data`, `anthropic-skills:xlsx` for exports.
- **KPI:** duplicate rate; field completeness; stale deals.

### RO2 Signal layer: intent and engagement
- **Why:** signals scattered across Apollo, GA4, LinkedIn, inboxes and ad platforms are useless until they land in one ledger keyed by account.
- **Level 3:** every signal source writes into `state/signals.jsonl` (and the CRM), on a schedule.
- **Assess:** signal ledger freshness and source diversity.
- **Execute:** `gtm.py signal add`, `sales:deal-signals`, `sales:inbox-sweep`, existing automations named in the profile.
- **KPI:** signals per week by source; accounts with a signal in 14 days.

### RO3 Fit and intent scoring per account
- **Why:** with limited founder hours, the order of work is the strategy. Fit times intent tells you who to touch today.
- **Level 3:** every account has a fit score (rubric in `scoring.md`), intent decays automatically, segments refresh daily, thresholds tuned from outcomes.
- **Assess:** `gtm.py score`; how many accounts lack a fit score.
- **Execute:** `gtm.py score`, `sales:account-tiering`, `typesafe:typesafe-ai` if building a model, `data:statistical-analysis` for threshold tuning.
- **KPI:** meeting rate by segment (hot should be several times cold).

### RO4 Routing: the right rep, right context
- **Why:** a hot signal handled tomorrow is a cold signal. Routing means the founder sees the account, the reason and the suggested next touch the same day.
- **Level 3:** hot segment changes trigger a same-day brief with context (who, why now, last touch, suggested message) in the founder's channel; in-deal accounts are shielded from automation.
- **Assess:** how inbound and hot accounts reach the founder today (Slack digest, inquiry triage, email).
- **Execute:** `sales:route-lead`, `sales:lead-triage`, `inquiry-triage`, `sales:account-context`, `sales:daily-briefing`.
- **KPI:** time from signal to first touch.

### RO5 Dashboards, attribution and agents
- **Why:** what is not measured gets cut. One dashboard from source to pipeline shows which pillar earns its time.
- **Level 3:** a live dashboard (sources, signals, segments, meetings, pipeline, revenue by first and last touch, AI SoV), scheduled agent runs, a weekly GTM review.
- **Assess:** dashboards live? scheduled tasks running? attribution fields?
- **Execute:** `data:build-dashboard`, `dataviz`, `data:create-viz`, `anthropic-skills:campaign-analytics`, `marketing:performance-report`, `sales:pipeline-review`, `sales:weekly-wrap`, `anthropic-skills:schedule`.
- **KPI:** dashboard freshness; % pipeline with known source.

---

<a id="flows"></a>
## Cross-pillar flows

These are why the pillars are one system, not five projects. Each is a handoff kind.

| Flow | From | To | Kind |
|---|---|---|---|
| Buyer questions from calls become pages | founder-content (FC2) | ai-visibility (AV1) | `buyer_questions` |
| Pages and AI gaps become posts | ai-visibility | founder-content | `content_idea` |
| Engagers become outbound targets | founder-content (FC5) | signal-outbound | `engager` |
| Hot accounts get founder comments | signal-outbound | founder-content (FC4) | `warm_up_account` |
| Scored accounts become audiences | revops (RO3) | paid-ads (PA1) | `audience_refresh` |
| Top organic posts get boosted | founder-content | paid-ads (PA4) | `top_post` |
| Ad and site engagement becomes signals | paid-ads (PA2, PA5) | revops (RO2) | `signals_batch` |
| Replies and meetings update scoring | signal-outbound | revops | `outcome` |
| Anything needing a human yes | any agent | founder | `approval_needed` |
| A profile fact turned out stale or wrong | any agent | revops | `profile_correction` |
| A finding outside your own five plays | any agent | the owning agent | `out_of_lane` |
