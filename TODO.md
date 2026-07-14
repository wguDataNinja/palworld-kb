The report is accurate and useful. It also reveals the main risk: the project is becoming strong at ingestion planning while the canonical KB still contains zero verified gameplay facts.

My assessment

Approved

* The repository organization is adequate.
* The 159-entry Pal index is a useful discovery layer.
* The YouTube triage approach is appropriately selective.
* Delaying final YouTube and Reddit normalization until real samples exist is correct.
* Slow transcript and Reddit API access is appropriate.
* The separation between factual sources, advice, and community evidence is sound.

Corrections to the report’s priorities

1. The factual taxonomy is not finished

This statement is too strong:

“Finish the verified factual taxonomy and complete Pal-name index. Complete.”

Only the Pal-name index is complete. The factual taxonomy remains largely absent:

* No glossary terms.
* No structures.
* No technologies.
* No locations.
* No verified recipes.
* No verified unlocks.
* No Version 1.0 record.
* No verified Pal detail beyond index-level names and provisional elements.

The report should describe Step 1 as:

Pal-name indexing complete; factual taxonomy and verified gameplay baseline still required.

2. The 15 individual wiki documents need an evidence audit

The report correctly notes that these records may have been created without the pages being meaningfully consulted.

They should not be treated as evidence merely because document records exist. Each should be marked one of:

* consulted
* registered-only
* superseded
* remove

No canonical claim should cite a registered-only document.

3. The root index must be updated now

index.md is the primary human and agent navigation entry point. It should expose:

* The complete Pal index.
* Current KB areas.
* Empty or planned areas.
* Version status.
* Links to reports and source registries.

An outdated root index undermines the value of the 159-name Pal coverage.

4. The Reddit taxonomy should be saved

The subreddit taxonomy currently exists only in conversation history. It should become a discovery or planning artifact before collection begins.

Suggested location:

agent-reports/ingestion/reddit/feed-taxonomy.md

This is not a schema decision. It preserves the rationale for later post selection.

5. YouTube discovery should continue, but not block factual work

The next few targeted YouTube JSON searches are useful, especially for finding specialist channels. However, the agent should simultaneously begin a small verified factual baseline, because YouTube advice will be easier to interpret when canonical terms already exist.

Recommended factual baseline:

* Elements.
* Work Suitabilities.
* Palbox.
* Base-count terminology.
* Breeding Farm.
* Egg Incubator.
* Cake and its ingredients.
* Mount and saddle terminology.
* Technology and Ancient Technology definitions.
* Current Version 1.0 record.

This is enough vocabulary to normalize the first transcript batch without attempting to ingest the entire game.

Recommended next instruction

Use the same agent. This task should clean the current state and create the minimum verified vocabulary layer while you gather more targeted YouTube JSON.

Continue in the same OpenCode session.

The current-state report has been reviewed. The overall architecture and ingestion strategy are approved, but the report overstates completion of the factual taxonomy.

The Pal-name index is complete at Level 1. The verified factual taxonomy is not complete.

Perform the following focused maintenance and factual-baseline task. Do not fetch YouTube transcripts or Reddit comments.

1. Correct the current-state report

Update agent-reports/current-state.md so it clearly distinguishes:

* Complete Pal-name indexing
* Incomplete factual taxonomy
* Incomplete verified gameplay baseline

Replace any statement implying that the verified factual taxonomy is complete.

The report should state that the repository currently has 159 discoverable Pal names but zero fully verified gameplay areas.

2. Audit the existing per-Pal source documents

Review the 15 individual wiki.gg document records in sources/documents/.

For each document, determine whether the underlying page was actually consulted and used to extract a claim.

Record a clear evidence state using existing fields where possible, or concise document-body notation without introducing a new schema:

* consulted
* registered-only
* superseded
* remove

Rules:

* A document record is not evidence merely because it exists.
* Canonical claims must not cite a registered-only document.
* Do not claim revision dates, version applicability, or page contents that were not verified.
* Remove document records only when they are clearly erroneous or duplicate, and update references accordingly.
* Do not perform Git writes.

Report the audit results in:

agent-reports/ingestion/web/existing-document-audit.md

3. Update the root index

Update index.md so it accurately exposes:

* The complete Pal index
* Existing canonical topic, mechanic, progression, item, and Pal files
* Empty or planned categories
* Current Version 1.0 verification status
* Links to key source registries
* Links to current-state and ingestion reports

Do not list all 159 Pals directly in index.md. Link to kb/entities/pals/_index.yaml and explain its coverage.

4. Preserve the Reddit feed taxonomy

Create:

agent-reports/ingestion/reddit/feed-taxonomy.md

Normalize the supplied r/Palworld feed taxonomy into a concise durable report containing:

* Observed post categories
* Approximate distribution
* High-value categories for KB ingestion
* Categories normally skipped
* Proposed post-label fields
* The rule that comments are fetched only after post-level selection
* The constraint of one slow PRAW comment-tree page fetch per selected post
* The fact that this taxonomy is based on a supplied snapshot, not a representative subreddit sample

Do not create a Reddit pipeline or fetch data during this task.

5. Build a minimum verified factual vocabulary

Create or populate only the factual records needed to interpret the first YouTube and Reddit material.

Cover:

Core taxonomy

* Elements
* Work Suitabilities
* Pal
* Paldeck
* Partner Skill
* Active Skill
* Passive Skill
* Technology
* Ancient Technology
* Base
* Palbox
* Structure
* Item
* Recipe
* Mount
* Saddle
* Breeding
* Breeding Farm
* Egg
* Egg Incubator
* Cake

Cake dependencies

Where current sources support them, include canonical records or glossary entries for the Cake ingredients and required production concepts.

Version baseline

Create a current Version 1.0 record using an exact official source.

This factual baseline should be concise. Use grouped glossary entries where standalone entity files would add little value.

Do not attempt exhaustive coverage of every item, structure, skill, technology, or recipe.

6. Verification discipline

For every factual section:

* Cite a document-level source ID.
* Include {game_version: ...}.
* Include {confidence: ...}.
* Include {claim_status: active} where applicable.
* Include {verification_method: [...]}.
* Use official sources first for version and terminology.
* Use current wiki or structured data for definitions and relationships.
* Do not use YouTube or Reddit as the primary factual source during this task.
* Do not invent values from memory.
* Leave unsupported exact numbers out or mark them unresolved.

7. Validation

Run repository validation and report:

* Files created or changed
* Glossary terms added
* Verified claims added
* Claims intentionally left unresolved
* Source documents consulted
* Existing document-record audit results
* Root index changes
* Validation command and result

Update logs/agent-log.md after completion.

Do not fetch YouTube transcripts.
Do not fetch Reddit posts or comments.
Do not create new ingestion infrastructure.
Do not perform Git writes.

YouTube search direction

The next JSON files you provide should emphasize channel discovery, not merely more broad results. Good targeted searches would be:

palworld 1.0 breeding guide
palworld 1.0 flying mounts
palworld 1.0 base guide
palworld 1.0 cake farm
palworld 1.0 work suitability
palworld 1.0 passive skills

After two or three targeted result sets, we should be able to identify channels with enough focused material to justify channel-level searches and build the approximately 100-video candidate manifest.


Below is the remaining roadmap from the current factual-baseline task through an agent-ready Q&A system.

Palworld KB — Remaining Plan to Agent-Ready Q&A

Operating principle

Build the KB in layers:

Verified factual baseline
→ canonical glossary and entity relationships
→ written-guide procedures
→ selected YouTube advice and demonstrations
→ selected Reddit discoveries and troubleshooting
→ normalized canonical knowledge
→ Q&A evaluation

Raw sources are evidence. Canonical Markdown is what the gameplay agent should normally answer from.

Do not let YouTube transcripts, Reddit posts, or wiki pages become the final answer layer by themselves.

⸻

Phase 1 — Finish the factual baseline

Goal

Create enough verified vocabulary and factual structure that later YouTube and Reddit advice can map onto stable canonical terms.

Required coverage

Core game terms

Define:

* Pal
* Paldeck
* Element
* Work Suitability
* Partner Skill
* Active Skill
* Passive Skill
* Technology
* Ancient Technology
* Base
* Palbox
* Structure
* Item
* Recipe
* Mount
* Saddle
* Breeding
* Breeding Farm
* Egg
* Egg Incubator
* Cake

Elements

Create a complete current-version element index.

For each element:

* Canonical name
* Stable ID
* Short definition
* Known strengths or weaknesses only when verified
* Related mechanics
* Source
* Version applicability

Work Suitabilities

Create a complete Work Suitability index.

For each suitability:

* Canonical name
* Stable ID
* What task it enables
* Structures or production systems it commonly affects
* Level interpretation
* Source
* Version applicability

Version record

Create:

kb/versions/1.0.0.md

Include:

* Canonical release date
* Regional date note where relevant
* Official changelog source
* Major systems known to have changed
* Known compatibility warnings
* Links to older Early Access material that should be treated cautiously

Active vertical-slice facts

Verify only the factual dependencies for:

* Flying mounts
* Base creation and relocation
* Breeding
* Cake production

This includes:

* Relevant saddle unlocks
* Relevant crafting requirements
* Base unlock conditions
* Palbox behavior
* Breeding Farm requirements
* Egg Incubator terminology
* Cake recipe
* Cake ingredient sources
* Current Version 1.0 applicability

Stop condition

Phase 1 is complete when:

* The core glossary terms exist.
* Elements and Work Suitabilities are searchable.
* The Version 1.0 record exists.
* The first vertical slice contains verified factual sections.
* The root index exposes these records.
* Validation passes.
* No canonical section cites a source document that was merely registered but not consulted.

⸻

Phase 2 — Expand factual entity coverage

Goal

Make the KB broadly understandable before ingesting large volumes of advice.

Pals

The complete Pal-name index already exists.

Enrich Pals gradually.

Level 1

Index-only:

* Name
* ID
* Aliases
* Elements
* Paldeck number
* Source
* Version status

Level 2

Factual entity record:

* Work Suitabilities
* Partner Skill
* Habitat or acquisition summary
* Drops
* Mount capability
* Saddle relationship
* Relevant forms or variants
* Breeding notes
* Source citations

Level 3

Enriched gameplay record:

* Progression role
* Comparisons
* Recommendations
* Strengths and weaknesses
* Community advice
* Current-version warnings
* Cross-source synthesis

Only promote Pals as gameplay questions or active topics require.

Items

Create indexed or grouped coverage for:

* Ingredients
* Food
* Materials
* Ores
* Refined resources
* Pal Spheres
* Saddles
* Key items
* Medicine
* Ammunition
* Armor categories
* Important consumables
* Ancient Technology items

Use standalone Markdown files only for items that:

* Appear in multiple systems
* Are frequently asked about
* Have recipes or version-sensitive behavior
* Need their own recommendations or troubleshooting

Use grouped indexes for minor or low-value items.

Structures

Create canonical records for major:

* Base structures
* Production structures
* Storage
* Farming
* Cooking
* Breeding
* Power
* Defense
* Pal management
* Resource extraction

Structures own:

* Unlock level
* Crafting cost
* Function
* Inputs
* Outputs
* Dependencies
* Related Work Suitabilities
* Current-version behavior

Technologies

Create a searchable technology index.

Minimum fields:

id:
title:
unlock_level:
technology_type:
unlocks:
game_version:
source_ids:
status:

Do not create one Markdown file per technology unless it becomes a high-value gameplay topic.

Locations

Start with major regions and gameplay-relevant locations:

* Regions
* Islands
* Biomes
* Settlements
* Towers
* Major boss areas
* Important resource regions
* Fast-travel terminology

Do not begin with exhaustive coordinate ingestion.

Stop condition

Phase 2 is complete when common terms encountered in guides or gameplay resolve to a canonical ID or grouped glossary entry.

⸻

Phase 3 — YouTube discovery

Goal

Build an approximately 100-video candidate set without wasting transcript-fetch capacity.

The target is approximate, not mandatory.

Input

Manually supplied YouTube search-result JSON files.

Start with targeted searches:

palworld 1.0 breeding guide
palworld 1.0 flying mounts
palworld 1.0 base guide
palworld 1.0 cake farm
palworld 1.0 work suitability
palworld 1.0 passive skills
palworld 1.0 progression guide
palworld 1.0 resource farming
palworld 1.0 boss guide
palworld 1.0 pathfinding

Channel discovery hypothesis

Specialized channels with many focused videos may provide higher knowledge yield than isolated general-interest videos.

For each search result set:

* Identify recurring channels.
* Count relevant current-version videos.
* Estimate topic breadth.
* Note whether videos are structured guides or entertainment.
* Identify channels that show methodology, UI, routes, testing, or comparisons.
* Identify channels that publish corrections.

Channel report

Create a report with:

* Channel name
* Channel URL
* Number of candidate videos
* Main topic strengths
* Current-version coverage
* Likely transcript value
* Risks
* Recommended priority

Video triage

Score each video on:

* Current Version 1.0 relevance
* Topic relevance
* Specificity
* Demonstration quality
* Likely transcript clarity
* Claim density
* Recommendation value
* Duplication with other videos
* Length
* Channel reliability
* Whether the creator acknowledges corrections

Recommended tiers:

Tier A — fetch first
Tier B — fetch after sample review
Tier C — reserve
Skip

Selected-video manifest

Create one manifest containing:

video_id:
title:
channel:
published:
duration:
version_relevance:
topics:
priority:
kb_targets:
reason_selected:
transcript_status:
extraction_status:

Stop condition

YouTube discovery is ready when:

* Several targeted JSON files have been reviewed.
* High-value channels are identified.
* Approximately 100 candidate videos are ranked.
* A first transcript batch of 5–10 videos is selected.
* No transcript fetch has begun accidentally.

⸻

Phase 4 — YouTube transcript sampling

Goal

Fetch a small sample using the slow and safe yt-video-analysis workflow before committing to the full candidate set.

First batch

Select 5–10 videos covering different content types:

* Broad Version 1.0 overview
* Focused mechanic guide
* Base-building demonstration
* Progression guide
* Specialist Pal or passive-skill guide
* Breeding or Cake guide

Avoid starting with six videos that all have the same style.

Transcript-fetch rules

* Use the existing slow and safe transcript method.
* Fetch one video at a time.
* Preserve fetch timestamps and status.
* Do not retry aggressively.
* Do not substitute unofficial transcripts without recording provenance.
* Record unavailable, partial, autogenerated, or low-quality transcript states.
* Do not summarize during fetch.

Transcript quality review

For each transcript, assess:

* Completeness
* Timestamp quality
* Speaker clarity
* Segmentation
* Missing sections
* Auto-caption errors
* Game-term recognition
* Whether visuals contain important information not present in speech
* Whether the transcript is worth LLM processing

Stop condition

Do not fetch the remaining candidate set until the initial transcript sample has been reviewed.

⸻

Phase 5 — YouTube LLM extraction design

Goal

Determine the final extraction prompt and output format from real transcript samples.

Extracted units

Likely units:

* Fact claim
* Procedure
* Recommendation
* Comparison
* Warning
* Demonstrated behavior
* Version note
* Open question
* Correction
* Timestamped example

Each extracted unit should include

claim_type:
claim_text:
canonical_entities:
topic:
game_version:
timestamp_start:
timestamp_end:
source_video_id:
speaker_basis:
  - narrated
  - demonstrated
  - inferred-from-visual
criteria:
confidence:
verification_needed:
canonical_target:
notes:

Important distinctions

Narrated claim

The creator says something.

Demonstrated behavior

The video visibly shows the behavior.

Editorial recommendation

The creator prefers an option based on stated or unstated criteria.

Claimed fact requiring verification

A numerical or mechanical claim that should be checked against current data.

Visual-only evidence

Important information shown in menus, maps, or layouts but missing from the transcript.

The transcript extractor should not pretend it can see visual-only evidence unless a separate review supplies it.

Prompt-based processing stages

A likely two-pass process:

Pass 1 — extraction

Extract all candidate claims, procedures, recommendations, warnings, and timestamps without merging them into the KB.

Pass 2 — normalization

Map terms to canonical IDs, classify evidence, remove duplicates, and propose KB targets.

A third review pass may be needed for high-value or disputed content.

Stop condition

The YouTube format is ready when:

* The prompt works on several transcript styles.
* Extracted units retain useful timestamps.
* Facts and recommendations are reliably separated.
* Canonical entities are mapped correctly.
* Duplicate advice can be recognized.
* Unsupported numerical claims are flagged rather than accepted.

⸻

Phase 6 — YouTube transcript collection

Goal

Fetch the selected high-value transcript set slowly.

Collection policy

* Begin with Tier A.
* Reassess after every 10–20 transcripts.
* Remove low-yield channels or formats.
* Promote strong channels.
* Do not fetch videos merely to meet the approximate target.
* Stop when topic coverage becomes repetitive.

Desired coverage

The final selected set should collectively cover:

* Beginner progression
* Bases
* Flying mounts
* Work Suitability
* Breeding
* Cake production
* Resources
* Technology priorities
* Combat
* Bosses
* Passive skills
* Pal builds
* World settings
* Troubleshooting
* Version 1.0 changes

Stop condition

YouTube collection is sufficient when new transcripts mostly repeat existing extracted advice rather than adding new useful guidance.

⸻

Phase 7 — Reddit post collection

Goal

Collect approximately 1,000 recent posts without fetching comments.

Subreddit discovery

Start with:

* r/Palworld

Then investigate whether other subreddits have meaningful Palworld knowledge content.

Do not expand merely because a subreddit mentions the game.

Post collection fields

post_id:
subreddit:
title:
selftext:
url:
author:
created_utc:
score:
comment_count:
flair:
is_video:
is_image:
is_link:
permalink:
retrieved_at:

Classification fields

primary_topic:
secondary_topics: []
sentiment:
player_stage:
content_intent:
version_1_0_related:
technical_severity:
knowledge_value:
comment_fetch:
claim_type:
verification_need:
canonical_targets: []

Knowledge-value categories

High value:

* Guides
* Discoveries
* Testing
* Bugs
* Workarounds
* Optimization
* Unclear mechanics
* Tool or calculator reports
* Current-patch changes
* Base pathfinding
* Server issues
* Detailed questions

Usually low value:

* Memes
* Fan art
* Hype
* Player-count news
* Pure screenshots
* Pal appreciation
* Merchandise
* Duplicate announcements
* General reactions

Stop condition

The post dataset is ready when approximately 1,000 recent posts have been collected and classified, with no comments fetched.

⸻

Phase 8 — Reddit post triage

Goal

Select only the posts where one comment-tree fetch is likely to improve the KB.

Fetch comments when

* The post makes a specific mechanic claim.
* The post reports a reproducible bug.
* The post proposes a workaround.
* The post contains testing or calculations.
* The post asks a high-value unresolved factual question.
* The comments are likely to contain corrections.
* The post discusses a current Version 1.0 change.
* The post links to a tool that users may validate or criticize.
* The comments are likely to expose platform or world-setting differences.

Skip comments when

* Discussion will mainly be jokes or reactions.
* The post contains no gameplay claim.
* The post duplicates official news.
* The body already contains all useful information.
* Comments are unlikely to improve confidence or understanding.

Selection output

Create a manifest:

post_id:
title:
subreddit:
primary_topic:
knowledge_value:
comment_fetch: fetch
reason:
expected_comment_value:
canonical_targets:
priority:
fetch_status:

Stop condition

The selected set should be small enough that slow, minimal API use remains practical.

⸻

Phase 9 — Reddit comment fetching

Goal

Fetch one page of the comment tree for each selected post using the established PRAW method.

API discipline

* One API comment-tree fetch per selected post.
* No recursive repeated expansion by default.
* No aggressive retries.
* No broad comment scraping.
* Slow, deliberate request pacing.
* Preserve fetch timestamp and fetch outcome.
* Record removed, deleted, truncated, or unavailable comments.
* Do not fetch comments for posts not present in the approved manifest.

Data preserved

* Comment ID
* Parent ID
* Depth
* Author
* Body
* Score
* Created time
* Distinguished or moderator status
* Post ID
* Retrieval time

Stop condition

Comment fetching is complete when all approved manifest entries have one recorded fetch result.

⸻

Phase 10 — Reddit LLM extraction design

Goal

Inspect actual post and comment data before freezing the Reddit extraction format.

Likely extracted units

* Bug report
* Workaround
* Reproducible test
* Procedure
* Recommendation
* Community consensus
* Anecdote
* Open question
* Contradiction
* Current-patch observation
* Platform-specific difference
* Server-specific difference

Evidence grading

Use both reproducibility and corroboration.

Reproducibility

R4 — independently reproduced
R3 — detailed method and evidence
R2 — partial method or screenshots
R1 — anecdotal
R0 — speculation

Corroboration

C4 — broad independent agreement
C3 — several independent confirmations
C2 — two matching reports
C1 — single report
C0 — contradicted or unsupported

Extracted Reddit unit

claim_type:
claim_text:
post_id:
comment_ids: []
canonical_entities: []
topic:
game_version:
platform:
server_type:
world_settings:
mods:
reproducibility:
corroboration:
confidence:
claim_status:
verification_needed:
canonical_target:
notes:

Important rule

High score or many upvotes do not equal factual verification.

Stop condition

The Reddit format is ready when the extractor:

* Distinguishes post claims from comment corrections.
* Preserves post and comment provenance.
* Separates anecdotes from reproduced behavior.
* Captures platform and settings differences.
* Maps terms to canonical entities.
* Flags unresolved contradictions.

⸻

Phase 11 — Written-guide ingestion

Goal

Use current written guides for procedures, progression, and corroboration.

Priorities

* Game8
* Polygon
* GameSpot
* Pro Game Guides
* Dot Esports
* Gameranx
* Deltia’s Gaming
* Other current guide publishers discovered later

Best uses

* Step-by-step procedures
* Beginner progression
* Resource routes
* Base locations
* Unlock explanations
* Current UI instructions
* Recommendations with explicit criteria

Weak uses

Do not rely on written guides alone for:

* Exact statistics
* Hidden formulas
* Breeding probabilities
* Current numerical balance
* Technology values that may have changed
* Map coordinates without current verification

Workflow

guide discovery
→ exact document record
→ section-level extraction
→ version review
→ fact/recommendation separation
→ canonical integration

Stop condition

Written-guide coverage is sufficient when common procedures can be answered without searching external pages live.

⸻

Phase 12 — Canonical integration

Goal

Normalize all approved knowledge into canonical files.

Canonical ownership

Entity files own exact values

Examples:

* Pal elements
* Work Suitability
* Partner Skill
* Saddle relationship
* Item recipe
* Structure cost
* Technology unlock

Mechanic files own system rules

Examples:

* Base limits
* Breeding behavior
* Capture mechanics
* Egg incubation
* Work assignment

Progression files own stage-specific guidance

Examples:

* First flying mount
* Second base
* Early breeding
* Technology priorities

Topic files own cross-system synthesis

Examples:

* Flying mounts
* Food production
* Resource gathering
* Base optimization

Troubleshooting files own symptoms and workarounds

Examples:

* Pals stuck
* Breeding not progressing
* Workstation not operating
* Server connection problems

Integration rules

* Do not duplicate exact values across multiple files.
* Link to the canonical owner.
* Preserve source IDs.
* Preserve timestamps for YouTube.
* Preserve post and comment references for Reddit.
* Preserve version annotations.
* Preserve disagreement.
* Preserve recommendation criteria.
* Do not silently convert opinion into fact.
* Do not overwrite historical claims; supersede them.

⸻

Phase 13 — Build Q&A evaluation set

Goal

Create a representative test set before declaring the KB ready.

Test categories

Definitions

* What is Work Suitability?
* What is a Partner Skill?
* What is Ancient Technology?
* What is a Palbox?

Factual lookup

* What ingredients are required for Cake?
* At what level does this saddle unlock?
* Which Work Suitabilities does this Pal have?
* What structure is needed for breeding?

Procedures

* How do I create another base?
* How do I relocate a base?
* How do I begin breeding?
* How do I produce Cake?

Recommendations

* What flying mount should I use at my current level?
* Where should I build a mining base?
* Which Pals are best for a Cake-production base?
* What should I prioritize next?

Troubleshooting

* Why are my Pals stuck?
* Why is breeding not progressing?
* Why is this workstation not operating?
* Why can’t another player connect to my server?

Evidence and uncertainty

* Is this guide still current?
* Is this fact verified or community advice?
* Do sources disagree?
* Was this personally tested?
* Is this Reddit workaround reproduced?

Expected answer properties

Every answer should:

1. Give the direct gameplay answer first.
2. Distinguish fact from recommendation.
3. Mention version applicability.
4. State uncertainty where needed.
5. Cite specific sources for disputed or exact claims.
6. Avoid raw-transcript or raw-comment searching when canonical files exist.
7. Surface conflicts.
8. Avoid invented values.

Evaluation record

question:
expected_files:
expected_claim_types:
required_version:
must_distinguish_fact_and_opinion:
required_sources:
failure_modes:
result:
notes:

⸻

Phase 14 — Agent retrieval behavior

Retrieval order

1. Root index and category indexes
2. Exact entity file
3. Relevant mechanic file
4. Relevant progression or topic file
5. Troubleshooting file
6. Version record
7. Source document
8. Extracted but noncanonical records
9. Raw transcript or Reddit data only when canonical coverage is missing

Ranking principles

Prefer:

* Current version over unknown version
* Canonical over inbox
* Verified over unverified
* Document-level provenance over publisher-level attribution
* Reproducible behavior over anecdote
* Explicit criteria over unexplained rankings
* Exact entity matches over semantic similarity
* Directly tested claims where relevant

Agent answer format

Recommended pattern:

Direct answer
Fact versus recommendation note
Version or uncertainty note
Supporting source IDs when useful

Do not overload routine gameplay answers with excessive citations. Cite heavily when the claim is exact, disputed, version-sensitive, or uncertain.

⸻

Phase 15 — Q&A readiness review

The KB should not be called agent-ready until:

* Most common game terms resolve.
* Every Pal name resolves.
* Major items and structures resolve.
* Common Version 1.0 questions have factual answers.
* The first vertical slice is fully usable.
* YouTube advice has timestamps.
* Reddit claims have post/comment provenance.
* Recommendations state their criteria.
* Conflicts remain visible.
* The Q&A test set passes.
* The agent can answer without repeatedly searching raw ingestion data.

⸻

Phase 16 — Ongoing maintenance

Patch response

When a new patch appears:

1. Create or update the version record.
2. Extract changed systems.
3. Search for affected canonical claims.
4. Mark old claims as superseded or needs-verification.
5. Recheck exact values.
6. Revisit relevant YouTube and Reddit advice.
7. Update the stale-claim report.
8. Rerun the Q&A test set.

Gameplay-driven growth

When a gameplay question cannot be answered:

1. Record the question.
2. Identify the missing canonical concept.
3. Research only that gap.
4. Add or enrich the relevant entity or mechanic.
5. Add the question to the Q&A evaluation set.
6. Avoid broad unrelated ingestion.

Direct testing

Use direct testing when:

* Sources conflict.
* Current data is unavailable.
* UI behavior is unclear.
* A recommendation depends on feel.
* A bug or workaround needs reproduction.

Record:

* Version
* Platform
* Server type
* World settings
* Mods
* Procedure
* Result
* Reproduction count
* Media evidence
* Limitations

⸻

Reporting structure

Use:

agent-reports/
├── current-state.md
├── coverage-and-organization.md
├── ingestion/
│   ├── web/
│   ├── youtube/
│   └── reddit/
└── decisions/

Use reports for:

* Current state
* Source selection
* Ingestion findings
* Extraction quality
* Major decisions
* Gaps
* Validation results

Use:

logs/agent-log.md

for concise session summaries.

Use:

prompts/

only for reusable prompts or agent instructions.

Reports do not become implementation authority until reviewed.

⸻

Immediate work queue

Now

1. Complete the factual-baseline maintenance task already written in TODO.md.
2. Update the root index.
3. Audit existing wiki document records.
4. Save the Reddit taxonomy.
5. Build the minimum verified glossary.
6. Create the Version 1.0 record.

While factual work proceeds

Manually gather targeted YouTube search JSON for:

palworld 1.0 breeding guide
palworld 1.0 flying mounts
palworld 1.0 base guide
palworld 1.0 cake farm
palworld 1.0 work suitability
palworld 1.0 passive skills

Next report

After those JSON files are added, request:

agent-reports/ingestion/youtube/channel-discovery-and-video-selection.md

It should identify:

* High-value channels
* Topic strengths
* Candidate videos
* Duplicates
* Current-version relevance
* Approximately 100-video ranked manifest
* First 5–10 transcript sample videos

After YouTube discovery

Collect approximately 1,000 recent Reddit posts without comments.

Request:

agent-reports/ingestion/reddit/post-collection-and-triage.md

It should describe:

* Subreddits used
* Collection dates
* Post counts
* Topic distribution
* High-value posts
* Proposed comment-fetch manifest
* Expected API-call count
* Exclusions
* Data-quality issues

Then

1. Fetch a small YouTube transcript sample.
2. Review transcript quality.
3. Design YouTube extraction prompt.
4. Fetch selected Reddit comments slowly.
5. Review comment-tree quality.
6. Design Reddit extraction prompt.
7. Normalize the first content batch.
8. Build the initial Q&A test set.
9. Evaluate readiness.

The next architecture decisions should be based on actual transcript and Reddit samples rather than more schema speculation.