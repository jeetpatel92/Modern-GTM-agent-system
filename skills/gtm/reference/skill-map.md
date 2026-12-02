# Skill, agent and connector map

Every GTM-relevant capability installed on this machine, mapped to the agent and play that
uses it. Invoke skills with the Skill tool by the exact name shown. Subagents are dispatched
with the Agent tool. Connector tools are deferred and their names carry a connector ID prefix,
so load them with ToolSearch by keyword (e.g. `+apollo website visitors`, `+notion query`,
`brand-radar sov`) rather than guessing the full name.

If a skill or connector is missing or unauthorised, note it as a blocker and continue with
the next best option; never stall the whole run on one tool. A `plugin:<name>` server listed as
needing authorisation does not mean the capability is gone: the same service is often connected
separately (Apollo, Ahrefs, HubSpot, Notion here), so load it with ToolSearch and try one cheap
read before declaring it blocked. When a plugin skill (e.g. `apollo:prospect`) names tools that
need authorisation, follow its steps with the equivalent connected tools.

Contents: [Connectors](#connectors) · [AI visibility](#av) · [Signal outbound](#so) ·
[Founder content](#fc) · [Paid ads](#pa) · [RevOps](#ro) · [Strategy and delivery](#strat) ·
[Deliberately unused](#unused)

<a id="connectors"></a>
## Connectors (MCP)

| Connector | ToolSearch keywords | Key tools | Used by |
|---|---|---|---|
| Apollo | `+apollo` | `apollo_mixed_people_api_search` (free), `apollo_mixed_companies_search` (1 credit), `apollo_people_bulk_match` / `apollo_people_match` (1 credit each), `apollo_organizations_job_postings` (1 credit), `apollo_website_visitors_domain_aggregates` (1 credit), `apollo_website_visitor_domain_tracker_*`, `apollo_emailer_campaigns_*`, `apollo_sequences_*`, `apollo_conversations_*`, `apollo_usage_stats_credit_usage_stats` | outbound, paid, revops, content |
| Ahrefs | `brand-radar`, `site-explorer`, `gsc-`, `social-media` | `brand-radar-sov-overview`, `brand-radar-ai-responses`, `brand-radar-mentions-overview`, `brand-radar-cited-pages`, `management-brand-radar-prompts`, `site-explorer-organic-competitors`, `gsc-keywords`, `social-media-posts`; call `doc` before first use; money values are USD cents | ai-visibility, content |
| SEO Gets (GSC + GA4) | `+seogets` or `get_site_performance` | `get_site_performance`, `list_site_queries`, `list_site_pages`, `list_content_changes` | ai-visibility, revops |
| HubSpot | `+hubspot` or `aeo` | `get_aeo_metrics`, `manage_aeo_prompts`, `manage_aeo_recommendations`, `search_intent_signals`, `search_crm_objects` | ai-visibility, outbound, revops |
| Notion | `+notion` | `notion-query-data-sources`, `notion-fetch`, `notion-create-pages`, `notion-update-page`, `notion-search` | revops (owner), all agents read |
| Gmail | `search_threads`, `get_thread`, `create_draft` | `search_threads`, `get_thread`, `create_draft` (drafts are fine; `send_message` needs a yes) | content (FC2), outbound (replies) |
| Google Calendar | `list_events` | meetings booked as outcomes | revops |
| Slack | `+slack` | `slack_send_message_draft` (draft), `slack_read_channel` | revops (briefs need a yes to post) |
| Google Drive | `search_files`, `read_file_content` | shared sheets and docs | revops |
| Canva / Adobe / Figma | `+canva`, `adobe`, `+figma` | creative production | content, paid |
| Claude in Chrome / built-in browser | `+claude-in-chrome` | sessions where the founder is present (LinkedIn) | outbound, content |

<a id="av"></a>
## gtm-ai-visibility (AV1 to AV5)

| Play | Skills | Subagents |
|---|---|---|
| AV1 answer-first pages | `anthropic-skills:ai-seo`, `seo-geo`, `seo-content-brief`, `seo-page`, `seo-content`, `seo-cluster`, `anthropic-skills:content-production`, `anthropic-skills:content-strategy`, `anthropic-skills:copywriting`, `seo-sxo`, `seo-flow`, `seo-plan` | `seo-geo`, `seo-content`, `seo-cluster`, `seo-sxo`, `seo-flow` |
| AV2 comparison pages | `seo-competitor-pages`, `anthropic-skills:competitor-alternatives`, `anthropic-skills:programmatic-seo`, `seo-programmatic`, `startup-competitors`, `marketing:competitive-brief`, `sales:competitive-intelligence` | `seo-sxo` |
| AV3 author and schema | `seo-schema`, `anthropic-skills:schema-markup`, `seo-technical`, `seo-sitemap`, `seo-hreflang`, `seo-images`, `seo-image-gen` | `seo-schema`, `seo-technical`, `seo-image-gen` |
| AV4 third-party mentions | `reddit-daily`, `linkedin-daily`, `seo-backlinks`, `seo-local`, `seo-maps`, `brand`, `anthropic-skills:launch-strategy` | `seo-backlinks`, `seo-local`, `seo-maps` |
| AV5 share of voice | `seo-geo`, `seo-profound`, `seo-ahrefs`, `seo-dataforseo`, `seo-seranking`, `seo-google`, `seo-bing`, `seo-drift` | `seo-geo`, `seo-google`, `seo-dataforseo`, `seo-drift` |
| Site health that blocks AI crawlers | `seo-audit`, `audit-website`, `seo-technical`, `seo-unlighthouse`, `seo-firecrawl`, `marketing:seo-audit`, `anthropic-skills:seo-audit`, `anthropic-skills:site-architecture`, `seo-ecommerce` | `seo-technical`, `seo-performance`, `seo-visual`, `seo-ecommerce` |
| Free tools as citation magnets | `anthropic-skills:free-tool-strategy`, `anthropic-skills:lead-magnet-brainstorm` | |

<a id="so"></a>
## gtm-signal-outbound (SO1 to SO5)

| Play | Skills |
|---|---|
| SO1 signals | `sales:deal-signals`, `sales:account-research`, `anthropic-skills:google-maps-list-builder`, `anthropic-skills:auto-research-public` |
| SO2 ICP, TAM, enrichment | `anthropic-skills:icp-onboarding`, `anthropic-skills:icp-prompt-builder`, `apollo:prospect`, `apollo:enrich-lead`, `anthropic-skills:blitz-list-builder`, `anthropic-skills:prospeo-search-api`, `anthropic-skills:prospeo-full-export`, `anthropic-skills:disco-like`, `anthropic-skills:list-quality-scorecard`, `sales:stakeholder-map` |
| SO3 verification | `apollo:enrich-lead`, `anthropic-skills:email-deliverability-audit` |
| SO4 infrastructure | `anthropic-skills:email-deliverability-audit`, `anthropic-skills:deliverability-test-public`, `anthropic-skills:deliverability-incident-response`, `anthropic-skills:spam-word-checker`, `anthropic-skills:smartlead-api`, `anthropic-skills:smartlead-inbox-manager` |
| SO5 sequences | `apollo:sequence-load`, `anthropic-skills:cold-email`, `anthropic-skills:cold-email-kickoff`, `anthropic-skills:cold-email-starter-kit`, `anthropic-skills:cold-email-weekly-rhythm`, `anthropic-skills:email-sequence`, `marketing:email-sequence`, `anthropic-skills:smartlead-campaign-upload-public`, `anthropic-skills:smartlead-spintax`, `anthropic-skills:personalization-subagent-pattern`, `sales:draft-outreach`, `linkedin-daily`, `sales:call-prep`, `sales:handle-objection`, `sales:schedule-meeting`, `anthropic-skills:positive-reply-scoring`, `anthropic-skills:marketing-psychology` |

<a id="fc"></a>
## gtm-founder-content (FC1 to FC5)

| Play | Skills | Subagents |
|---|---|---|
| FC1 posts | `personal-brand-architect`, `anthropic-skills:social-content`, `anthropic-skills:content-creator`, `anthropic-skills:social-media-manager`, `anthropic-skills:x-twitter-growth`, `anthropic-skills:tweetclaw`, `marketing:content-creation`, `marketing:draft-content`, `design`, `banner-design`, `slides`, `design-system`, `ui-styling`, `adobe-for-creativity:adobe-create-social-variations`, `adobe-for-creativity:adobe-resize-photos-and-videos` | `brand-voice:content-generation` |
| FC2 from sales calls | `sales:call-summary`, `sales:customer-voice`, `sales:win-loss-review`, `enterprise-search:search`, `enterprise-search:knowledge-synthesis` | `brand-voice:conversation-analysis` |
| FC3 voice and quality | `brand-voice:brand-voice-enforcement`, `brand-voice:enforce-voice`, `brand-voice:discover-brand`, `brand-voice:generate-guidelines`, `brand-voice:guideline-generation`, `anthropic-skills:content-humanizer`, `anthropic-skills:humanizer`, `anthropic-skills:copy-editing`, `marketing:brand-review`, `brand` | `brand-voice:quality-assurance`, `brand-voice:document-analysis` |
| FC4 comments and DMs | `linkedin-daily`, `reddit-daily`, `sales:draft-outreach` | |
| FC5 engagers | `anthropic-skills:competitor-engagers`, `apollo:enrich-lead`, `anthropic-skills:social-media-analyzer` | |

<a id="pa"></a>
## gtm-paid-ads (PA1 to PA5)

| Play | Skills |
|---|---|
| PA1 audiences | `sales:account-tiering`, `anthropic-skills:paid-ads`, `anthropic-skills:marketing-demand-acquisition` |
| PA2 visitor matching | `anthropic-skills:analytics-tracking`, `seo-google` |
| PA3 retargeting | `anthropic-skills:paid-ads`, `anthropic-skills:ad-creative`, `anthropic-skills:campaign-copywriting`, `anthropic-skills:campaign-strategy`, `marketing:campaign-plan`, `banner-design`, `design`, `adobe-for-creativity:adobe-create-social-variations`, `adobe-for-creativity:adobe-resize-photos-and-videos`, `anthropic-skills:page-cro`, `anthropic-skills:form-cro`, `anthropic-skills:modern-web-design`, `anthropic-skills:frontend-design`, `anthropic-skills:lovable-website-builder` (landing pages) |
| PA4 thought leader ads | `anthropic-skills:social-media-analyzer`, `anthropic-skills:paid-ads` |
| PA5 engagement to CRM | `anthropic-skills:campaign-analytics`, `marketing:performance-report`, `anthropic-skills:experiment-design` |

<a id="ro"></a>
## gtm-revops (RO1 to RO5)

| Play | Skills |
|---|---|
| RO1 one clean CRM | `sales:crm-hygiene-check`, `sales:setup`, `data:validate-data`, `data:explore-data`, `data:data-context-extractor`, `anthropic-skills:xlsx`, `anthropic-skills:google-workspace` |
| RO2 signal layer | `sales:deal-signals`, `sales:inbox-sweep`, `sales:log-activity`, `inquiry-triage` |
| RO3 scoring | `sales:account-tiering`, `data:statistical-analysis`, `typesafe:typesafe-ai`, `anthropic-skills:positive-reply-scoring` |
| RO4 routing | `sales:route-lead`, `sales:lead-triage`, `sales:account-context`, `sales:rep-context`, `sales:daily-briefing`, `sales:end-of-day`, `inquiry-triage` |
| RO5 dashboards and agents | `data:build-dashboard`, `data:create-viz`, `data:data-visualization`, `dataviz`, `data:analyze`, `data:sql-queries`, `data:write-query`, `anthropic-skills:campaign-analytics`, `anthropic-skills:analytics-tracking`, `anthropic-skills:marketing-ops`, `marketing:performance-report`, `sales:pipeline-review`, `sales:forecast`, `sales:weekly-wrap`, `sales:team-pipeline`, `sales:deal-review`, `sales:deal-advance-gap`, `sales:deal-slip-scenario`, `sales:update-opportunity`, `sales:customer-health`, `sales:renewal-radar`, `sales:expansion-whitespace`, `anthropic-skills:churn-prevention`, `anthropic-skills:schedule`, `schedule`, `operations:status-report`, `operations:process-doc`, `operations:runbook`, `operations:process-optimization`, `operations:risk-assessment`, `operations:compliance-tracking`, `operations:vendor-review`, `productivity:task-management`, `claude-api` (when building agents in code) |

<a id="strat"></a>
## gtm-conductor: strategy, planning and delivery

| Need | Skills |
|---|---|
| Positioning and messaging | `startup-positioning`, `anthropic-skills:marketing-strategy-pmm`, `anthropic-skills:marketing-context`, `marketing:competitive-brief`, `startup-competitors`, `sales:competitive-intelligence` |
| Plans and campaigns | `marketing:campaign-plan`, `anthropic-skills:campaign-strategy`, `anthropic-skills:launch-strategy`, `anthropic-skills:marketing-ideas`, `anthropic-skills:content-strategy`, `anthropic-skills:pricing-strategy`, `anthropic-skills:experiment-design`, `operations:capacity-plan` |
| Account plans | `sales:account-plan`, `sales:close-plan`, `sales:call-prep`, `sales:stakeholder-map` |
| Client onboarding (new profile) | `business-discovery-questionnaire`, `anthropic-skills:icp-onboarding`, `brand-voice:discover-brand`, `startup-design` |
| Deliverables | `anthropic-skills:docx`, `anthropic-skills:pptx`, `anthropic-skills:pdf`, `anthropic-skills:xlsx`, `slides`, `anthropic-skills:docs`, Artifact tool for shareable pages |
| Memory and recall | `productivity:memory-management`, `enterprise-search:digest` |

<a id="unused"></a>
## Deliberately unused

`human-resources:*` (hiring), `figma:figma-code-connect` / `figma-swiftui` / `figma-shaders`
(engineering design handoff), `replica-*` (site cloning; use only for a landing page the
founder asked for), `anthropic-skills:app-store-optimization` (no app), `pdf-viewer:*` (only
when a PDF is the input), `keybindings-help`, `update-config`, `code-review`, `simplify`,
`security-review`, `init`, `run`, `plugin-authoring` (engineering workflow, not GTM).
