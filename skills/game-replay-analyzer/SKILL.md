---
name: game-replay-analyzer
description: "Analyze TCG, LCG, and card-driven board game video replays (Sorcery: Contested Realm, Flesh and Blood, Magic: The Gathering, Lorcana, Netrunner, Arkham Horror LCG, Oath: Chronicles of Empire & Exile / New Foundations, Arcs, Pax Pamir) using strict turn-by-turn or round-by-round narrative play-by-play, a 30-second newcomer primer, modular game adapters, inline bracketed card effects on first mention, selective non-cluttering footnotes for high-impact rules and caster jargon, local references/*_card_index.csv card art lookup with dedicated card database image retrieval fallback, and game-native board checkpoints."
---

# Game Replay Analyzer

Analyze collectible card game (TCG/LCG) and card-driven board game video replays (*Sorcery: Contested Realm*, *Flesh and Blood*, *Magic: The Gathering*, *Lorcana*, *Netrunner*, *Arkham Horror LCG*, *Oath: Chronicles of Empire & Exile / New Foundations*, *Arcs*, *Pax Pamir*) by gating tool-call budget upfront, scoring transcript information density, onboarding new viewers with a 30-second primer, explaining every new card's main rules text inline in parenthetical brackets on first mention (omitting flavor/type-line filler), **selectively footnoting (`[^1]`) high-impact game terms, board state changes, and caster/table jargon based on importance vs. text pacing (never cluttering a paragraph with too many footnotes at once)**, **checking local `references/` card art indices first before falling back to dedicated official/community card databases**, delivering a clean timestamp-free turn-by-turn or round-by-round narrative breakdown, and reconstructing game-native board checkpoints.

## When to Use

- The user shares a YouTube video or stream of a TCG, LCG, or card-driven board game match/playthrough and asks for a play-by-play summary, turn-by-turn or round-by-round breakdown, or tactical recap.
- The user wants a clean, readable replay report without timestamp clutter, where card effects appear inline on first mention, key rules/caster jargon are tucked into paced footnotes, and card art is resolved from local `references/` indices first (for games whose card libraries are not web-search indexed, such as *Oath*) before falling back to dedicated card databases.

## Workflow

### Step 0: Tool-Call Budget, Input Gate & Modular Game Adapter

Each assistant turn has a limited number of sequential tool-call rounds (typically ~4–5 rounds, where loading the skill already uses Round 1). A complete replay report with verified card art typically requires **1–2 dedicated rounds** after locating the video: one round to fetch/inspect the transcript (`youtube:get_video_information`) and read any matching `references/*_card_index.csv` index, plus one optional fallback round (`image_agent:fetch_images`) only if curated cards are missing from local `references/`.

- Check `references/` for a matching `<game>/INDEX.md` or `<game>_card_index.csv` before spending a round on `image_agent:fetch_images`. If all curated cards match the local reference index, no `image_agent:fetch_images` round is needed; if some curated cards are unindexed, reserve the `image_agent:fetch_images` round strictly for those unindexed cards.

Before starting a full report, evaluate the user's input:

1. **No Direct YouTube URL Provided (Vague Search Request):**
   - Run **at most ONE** `youtube:search` call (you may batch 2–3 search queries in parallel in that single round) to identify candidate match/playthrough videos.
   - **STOP and ask the user to confirm before generating the report:** Present the top 2–3 matching videos (title, channel, duration, URL) and ask the user to pick one (or paste a specific URL/timestamp) so the next turn has its full tool-call budget dedicated to transcript analysis and card art lookup/retrieval. Do **not** kick off a partial text-only report in the search turn.

2. **Direct URL to a Long Multi-Match VOD (over 2 hours) Without a Match Timestamp:**
   - Applies to multi-match streams or tournament VODs (such as 6–11 hour broadcasts containing multiple separate games)—do **not** spend multiple sequential rounds fishing blindly through them if it will starve the card art lookup/retrieval round. (Single-game board-game playthroughs that naturally run 2–4+ hours, such as a 4-player *Oath* session, are **not** multi-match VODs and proceed directly under Rule 3 below.)
   - Make **1** targeted `youtube:get_video_information` call to check for match/game boundaries. If the target match is not immediately located in that single round, pause and ask the user for the approximate timestamp or player/faction names (or offer to analyze the opening feature game found in that call) rather than writing an incomplete report without card art.

3. **Direct URL to a Single Match/Game Replay (including 2–4+ hour Single-Game Board-Game Playthroughs, or VOD with Known Timestamps):**
   - Proceed directly to Step 1 in Round 2, leaving Round 3+ open for `references/` index lookup and (only when unindexed cards remain) a batched `image_agent:fetch_images` call, and activate the matching **Game Adapter**:
     - *Sorcery: Contested Realm:* 5x4 Site Grid (Mana + elemental Threshold), 20-life Avatars, spatial adjacency across Surface/Subsurface/Void, and **Death's Door** at 0 life.
     - *Flesh and Blood:* 20/40-life Heroes, Pitch/Resources, Combat Chain, Equipment/Weapons, Arsenal, Go Again/Dominate.
     - *Magic / Lorcana / LCGs (Netrunner, Arkham Horror):* Life/Lore/Agenda/Doom totals, Mana/Ink/Credits/Resources, Battlefield/Servers/Locations, Stack/Interaction windows.
     - *Card-Driven Board Games (Oath, Arcs, Pax Pamir, Dune: Imperium):* Multi-player round structure (`Round 1`, `Round 2`, etc.), faction/role asymmetry, core currencies (Favor/Secrets, Spice/Solari, Rupees), regional map grids, and post-game Chronicle/Legacy mutations. For *Oath: Chronicles of Empire & Exile / New Foundations*, use the prebaked card art index at `references/oath/INDEX.md` (sharded for browsing) or `references/oath_card_index.csv` (local master) first.

### Step 1: Fetch Transcript and Run Diagnostic Gate

1. Retrieve the video metadata and timestamped transcript using `youtube:get_video_information` (set `fetch_audio_video_tokens=false` first to evaluate transcript quality fast).

2. Locate the target match/game window using timestamps internally (look for opening mulligans/setup, avatar/faction reveals, `"GG"`, or coronation/scoring ceremonies) so you know exact turn/round order and can anchor backward reconstructions—**but do NOT print `[HH:MM:SS]` timestamps in the final report**.

3. Score the transcript across five diagnostic signals before writing the report:
   - **Caster / Table Density:** Do players or casters name specific cards, life/resource totals, and legal interactions, or is gameplay background noise?
   - **Spatial Grounding:** Do players/casters call out numbered grid squares (`"site 14"`), named map regions/sites (`"Narrow Pass"`, `"Shrouded Wood"`), or lane adjacency?
   - **Broadcast Continuity:** Is coverage continuous from Turn/Round 1 to the end, or are there mid-game breaks and cutaways that create state jumps?
   - **Local Card Reference Index & Dedicated Card Database Availability:** First inspect `references/` (check skill-bundled `references/` inside the skill directory first, then `<repo-root>/references/` if running in a workspace) for a sharded manifest (`references/<game>/INDEX.md`) or prebaked `*_card_index.csv` (master schema: `card_id,card_name,card_type,set_or_pool,orientation,card_url,image_url`).
     - **Browsing Size Rule (`browsing:browse`):** When reading references over web browsing, **NEVER rely on a single large CSV over ~12 KB** (web-browsing tools often return a truncated snippet around ~13.6 KB). Instead, read `references/<game>/INDEX.md` first and batch-fetch only the `< 11 KB` shard CSVs needed for the curated cards in parallel.
     - For *Oath*, the index covers all **570** non-Clockwork English cards (`Base Game` + `New Foundations`, including `card_type` and `orientation`: `portrait`/`landscape`/`square`, with Markdown-safe `%28`/`%29`/`%27` pre-encoded `image_url`s):
       - **For web browsing / raw URLs:** Use `references/oath/INDEX.md` and its 8 `< 11 KB` shards (`oath_visions_sites_banners.csv`, `oath_relics.csv`, `oath_edifices.csv`, `oath_legacies_chronicle.csv`, plus `oath_denizens_a_d.csv`, `e_l`, `m_r`, `s_z`).
       - **For local filesystem or attached upload:** Read the single master `references/oath_card_index.csv`.
     - Fall back to dedicated official or community card libraries (`cards.buriedgiant.com` for *Oath*, `curiosa.io` / `fourcores.xyz` for *Sorcery*, `scryfall.com` for *Magic*, `fabrary.net` for *Flesh and Blood*, `dreamborn.ink` for *Lorcana*, `netrunnerdb.com` / `arkhamdb.com` for LCGs) for games without a local index or curated cards absent from the CSV.
   - **Image Orientation & Edition:** Can clean, standard **non-foil** card/site renders be resolved cleanly (via the local `references/` index or `image_agent:fetch_images`, avoiding foil-glare photos or rotated scans)?

4. Select one of three reporting modes and state the selected mode plus confidence level at the top of the report:
   - **Mode A (High-Confidence Tactical Play-by-Play):** Dense card, resource/life, and spatial coordinate callouts with continuous coverage. Deliver strict turn-by-turn or round-by-round narrative, curated inline card images, and exact game-native board snapshots.
   - **Mode B (Turn-by-Turn / Round-by-Round Narrative + Reconstructed Boards):** Strong card and resource/life callouts, but sparse coordinates or brief broadcast breaks. Deliver strict chronological narrative, curated inline card images, and board snapshots explicitly labeled as *logical reconstructions* based on spatial rules.
   - **Mode C (High-Level Narrative Summary):** Casual banter with sparse card mentions. Deliver a high-level turn/round summary of key moments and note that visual frame inspection (`fetch_audio_video_tokens=true`) is needed for exact board states.

### Step 2: HARD PRE-GENERATION GATE - Local Reference Index Lookup & Batch Art Retrieval

**CRITICAL: DO NOT generate any part of the match report until card art resolution has completed in the current turn:**

- **Tier 1 (Local `references/` Index First — Trust Directly):** If a matching `references/<game>/INDEX.md` (with `< 11 KB` shards) or `references/*_card_index.csv` exists for the detected game, read and query it in the current turn before making any web image search calls. **Treat `references/` index rows as pre-verified ground truth**—do **not** probe CSV `image_url` values over HTTP and do **not** call `image_agent:fetch_images` to re-verify them.
- **Tier 2 (`image_agent:fetch_images` Fallback):** For games without a local reference index, OR for curated cards not matched in the CSV, execute `image_agent:fetch_images` (`needs_visual_inspection=true`) in the current turn before writing the report.

**MANDATORY SELF-CHECK BEFORE EMITTING ANY CARD IMAGE:**

- **For Tier 1 (CSV-indexed) cards:** Verify that `card_id`, `card_name`, `orientation`, and `image_url` were read **verbatim** from the loaded `references/` CSV shard or master CSV in the current turn (trusting the CSV entry directly without network verification). **NEVER construct or guess CDN URLs from a card name** (some CDN filenames differ from `card_name`—for example, `Oathkeeper of Devotion (NF)` (`OATH-263-NF`) uses `https://cardcdn.buriedgiant.com/cards/oath/en-US/Devotion%20Oath%20%28NF%29.webp`, not `Oathkeeper%20of%20Devotion%20%28NF%29.webp`). Also verify no unescaped `(` or `)` appears inside any Markdown `![alt](url)` link.
- **For Tier 2 (`image_agent:fetch_images`) cards:** Verify that `image_agent:fetch_images` was explicitly executed in your current turn's tool calls, and copy the exact `image_tag` string returned in the response (`image_agent_tag_...`) into an `<Image>` tag. **NEVER guess, invent, or reuse `image_tag` IDs from memory or earlier turns, and NEVER put `image_agent_tag_...` inside Markdown `![...](image_agent_tag_...)` syntax.**
- **Omit If Unresolved:** If any curated card is missing from the local `references/` index, either actually execute `image_agent:fetch_images` in this turn and embed its returned `<Image>` tag, OR **omit that card's image completely**—never emit a synthetic placeholder tag.

Because every newly mentioned card receives an inline bracketed effect explanation (`**Card Name** (*[...]*)`), embedding an image for every mundane filler card or vanilla token adds vertical bloat without helping the reader. Instead, curate the image batch deliberately:

1. **Normalize Card Names Against `references/` First:**
   - Immediately after reading the transcript in Step 1, use any loaded `references/` CSV index as the canonical spelling dictionary to normalize phonetic speech-to-text misspellings to official card titles (for example, `"Ring of Morana"` -> `Ring of Morrigan`, `"Wizards Conclave"` -> `Wizard's Conclave` (`OATH-208`), `"Tinkers Fair"` -> `Tinker's Fair (NF)` (`OATH-013-NF`)). Omit ungrounded or out-of-context side-game references.
   - **Edition & Suffix Matching Rules:** When matching transcript mentions against `references/` CSV rows, compare case-insensitively while ignoring punctuation differences (apostrophes, hyphens) and optional edition suffixes like `(NF)`—for example, `"Keep"` matches `Keep (NF)` (`OATH-005-NF`), `"Alchemist"` matches `Alchemist (NF)` (`OATH-009-NF`), and `"Oathkeeper of Devotion"` matches `Oathkeeper of Devotion (NF)` (`OATH-263-NF`). Use `set_or_pool` (`Base Game Only`, `Base + NF`, `New Foundations`, `Base Game`) to disambiguate if multiple printings exist for the same base name.

2. **Select Cards Worth an Image Insert (Curated Visual Pacing Rule):**
   - **ALWAYS include:** Players' **Avatars / Heroes / Identities / Oathkeeper cards** (plus any shifted masks for **Imposter** and any signature cards explicitly named on an Avatar's text).
   - **ALWAYS include:** **Key turning-point cards and pivotal interactions** (major threats, sweepers, combo pieces, Relics/Visions, game-winning finishers, and signature sites/locations that shape board geometry).
   - **Visual Pacing Anchor:** In 2-player TCG/LCG matches, include **1–2** card image inserts per turn highlighting the turn's defining card or interaction. In multi-player board games, include **1–2** card image inserts per round for the round's pivotal Denizen, Relic, Edifice, or Vision.
   - **SKIP images for:** Generic/vanilla tokens (such as basic **Skeleton**, **Foot Soldier**, or **Bandit** tokens) and minor utility cantrips or routine early site drops that do not drive a pivotal board swing. Their inline bracketed effect callout in the prose is sufficient.

3. **Two-Tier Art Resolution (`references/` First, Card Database Fallback Second):**
   - **3a. Local `references/` Lookup First:**
     - Check skill-bundled `references/` first, then `<repo-root>/references/`:
       - When reading via web browsing (`browsing:browse`), read `references/<game>/INDEX.md` first (e.g., `references/oath/INDEX.md`) and batch-fetch only the `< 11 KB` shards needed for the curated cards in parallel so no file truncates.
       - When reading locally or from uploaded files, read `references/<game>_card_index.csv` (e.g., `references/oath_card_index.csv`).
     - Extract the exact `(card_id, card_name, card_type, set_or_pool, orientation, image_url)` row for every curated card that matches and **trust the indexed row directly** without HTTP probing.
     - Do **not** query `image_agent:fetch_images` for cards already resolved via `references/` (CDN hosts such as `cardcdn.buriedgiant.com` are not indexed in web search).
   - **3b. Dedicated Card Database Fallback (`image_agent:fetch_images`):**
     - Run `image_agent:fetch_images` **only** for games without a local `references/` index or for curated cards absent from the CSV.
     - Check dedicated card databases (`cards.buriedgiant.com` for *Oath*, `curiosa.io` / `fourcores.xyz` for *Sorcery*, `scryfall.com` for *Magic*, `fabrary.net` for *Flesh and Blood*, `dreamborn.ink` for *Lorcana*, `netrunnerdb.com` / `arkhamdb.com` for LCGs).
     - Call `image_agent:fetch_images` **once** with `needs_visual_inspection=true` and a `queries` array tailored to pull clean digital renders:
       - For TCGs/LCGs: `"<Official Card Name> <Game Name> non-foil standard card"` (e.g., `"Atlantean Fate Sorcery Contested Realm non-foil standard card"`).
       - For unindexed *Oath* cards: `"<Official Card Name> Oath cards.buriedgiant.com"` or `"<Official Card Name> Oath Chronicles of Empire and Exile card"`.
     - Visually inspect the returned images to verify they depict actual card artwork matching the card title, rejecting foil-glare photos, diagonal/angled table photos, or off-target characters. If a card is not indexed and returns no valid card image, cleanly omit its image rather than forcing a bad result.

4. **Map & Embed Strictly by Verified Source:**
   - Build a lookup map pairing each selected card name to its verified source (`card_id` + `orientation` + pre-encoded `image_url` from CSV, or exact `image_tag` from `image_agent:fetch_images`).
   - **For CSV-indexed cards (Tier 1):** Emit the CSV `image_url` as a standalone Markdown image block on its own line (separated by `---` dividers) immediately after the turn/round paragraph (or Avatar/Faction tracker entry) where that card first appears. `references/oath/` and `references/oath_card_index.csv` already ship with `%28`, `%29`, and `%27` pre-encoded; always verify no unescaped `(` or `)` remains inside `![alt](url)`, and automatically include `[Landscape Site]` in the alt text whenever `orientation == landscape` (such as *Oath* Sites, Visions, and Legacies)—for example:
     `![Keep (NF) (OATH-005-NF — New Foundations)](https://cardcdn.buriedgiant.com/cards/oath/en-US/Keep%20%28NF%29.webp)`
     `![Fair Isle (NF) (OATH-S01-NF — Site) [Landscape Site]](https://cardcdn.buriedgiant.com/cards/oath/en-US/Fair%20Isle%20%28NF%29.webp)`
     When exporting to HTML or when a downstream exporter consumes the report, preserve `card_id`, `image_url`, and `card_url` (`https://cards.buriedgiant.com/card/<card_id>`) verbatim.
   - **CSP & Export Surface Behavior:** CSV-backed CDN URLs (e.g., `cardcdn.buriedgiant.com`) are CORS-open (`access-control-allow-origin: *`) and render cleanly in Markdown viewers, Canvas/HTML artifacts, and downstream HTML exporters (`sorcery-match-exporter`), whereas CSP-restricted chat bubbles (such as Gemini web chat) may suppress external `![...](https://...)` images inline. Always emit the clean pre-encoded Markdown embeds + orientation tags so Canvas/HTML export renders every indexed card image, and briefly note this in the Diagnostic Pass when running in a chat surface.
   - **For `image_agent:fetch_images` cards (Tier 2):** Embed each selected card's `<Image>` block once—at the start of its own line with flat LMDX structure, immediately after the turn/round paragraph (or Avatar/Faction tracker entry) where that card first appears—separated by `---` dividers. Never wrap `image_agent_tag_...` inside Markdown `![...](...)` syntax.
   - **Strict Prohibition:** NEVER emit raw Markdown image URLs from memory or guessed URL patterns (raw URLs are strictly restricted to verbatim `image_url` values read from `references/` CSVs in the current turn, with only `%28`/`%29`/`%27` escaping if an unescaped CSV is loaded), NEVER fabricate `image_tag` strings, and NEVER call `image_generation_tool`.

5. **Orientation Marker for Landscape Cards & Sorcery Sites:**
   - Whenever a landscape card (such as a *Sorcery* Site or any `orientation == landscape` card in `references/`, including *Oath* Sites, Visions, and Legacies) is embedded, **always tag its orientation explicitly in the `<Image>` `caption` attribute or Markdown image alt text** so downstream exporters (like HTML export) can automatically rotate or style horizontal scans:
     - Horizontal/landscape scan: include `[Landscape Site]` in the caption/alt text.
     - Sideways vertical scan (90 degrees rotated): include `[Rotated Site -90deg]` (or `[Rotated Site +90deg]` if clockwise) in the caption/alt text.

### Backward Reconstruction & Finishing Clarity

When commentary or camera framing leaves a player's actions on Turn/Round X ambiguous—or when the final sequence/scoring is abrupt or unclear in the transcript:

1. **Anchor Forward:** Identify the earliest subsequent turn/round in the transcript where the resulting site, unit position, life/resource total, or card state is confirmed.
2. **Work Backward via Rules:** Use game-native spatial adjacency, placement rules, action timing, and resource availability to narrow down what must have happened on Turn/Round X.
3. **Label Clearly as "Likely":** Write *"Likely [inferred play] (inferred from Turn/Round Y: [rule or board evidence])."* Never present a backward inference as an observed fact if it wasn't explicitly called out.
4. **Clarify Abrupt / Unclear Endings:** When the transcript cuts to a concession or skips exact damage/combat math on the final turn/round, explicitly note what is observed versus what is inferred/unresolved about how lethal or victory pressure unfolded.

### Step 3: Structure the Replay Report (Strict Chronological Narrative Layout)

Organize the report using this layout (only after Step 2 is complete)—**do NOT group turns into 3 Acts, do NOT use turn-by-turn tables, and do NOT include `[HH:MM:SS]` timestamp callouts anywhere in the output**:

1. **Skill Diagnostic Pass:** Briefly note the detected game system, match/campaign coverage, selected Mode (A, B, or C), transcript confidence, and any matched `references/` index (`references/<game>/INDEX.md` shards or `references/*_card_index.csv`) plus card-art resolution coverage (how many curated cards resolved locally via `references/` vs. fetched via `image_agent:fetch_images` vs. omitted, noting if exporting to HTML/Canvas renders external CDN images that a CSP-restricted chat bubble may hide).
2. **Newcomer's 30-Second Primer:** 4 crisp bullets explaining the detected game's **Win Condition**, **Resources**, **Core Zones**, and **Signature Mechanic** so first-time viewers understand the fundamentals before diving in.
3. **Match Cheat Sheet Table:** A compact 3-row summary mapping **Phase (Early / Mid / Late Game)**, **Key Turning Point Card(s)**, **Tactical Impact on the Board**, and **Life / Regime / Score Totals**.
4. **Avatar / Hero / Faction & Collection Tracker:** Identify all players' Avatars, Heroes, or Factions/Roles (with their card image embeds), **explaining what each Avatar/Faction does (with inline bracketed rules text on first mention) and how its gameplan/playstyle plays out**, including any signature cards or legacies. If a player pilots **Imposter**, list each mask burned from their 10-card side Collection in chronological order, noting when each mask was equipped and knocked off.
5. **Strict Turn-by-Turn or Round-by-Round Play-by-Play (Prose + Visual Anchors):**
   - Break the replay down **individually turn by turn** (`### Turn 1 - [Player A] (Play) & [Player B] (Draw)`) for 2-player TCG/LCG matches, or **individually round by round** (`### Round 1 - [Key Theme]`) for multi-player board games. **Never lump multiple turns/rounds together into Acts or multi-turn summary tables.**
   - Within each turn/round, separate each player's actions (`**Turn X (Player A):**` or `**Round X (Player Name — Role):**`) with **clean prose—NO `[HH:MM:SS]` timestamps**, preceded by a compact status line showing Life/Regime, Resources/Sites, and key board state changes.
   - **Card Rules ALWAYS Inline on First Mention (Mechanical Text Only):** Every time a notable card (Avatar, Minion, Denizen, Spell, Aura, Artifact, Relic, Edifice, Vision, or non-basic Site) is introduced for the **first time** in the prose, immediately call out **only its main rules text or core mechanical effect** inline in italics/parentheses—for example: **Troll Bridge** (*"The first time a lone enemy enters here each turn, strike it unless they discard a card"*) or **Queen of Midland** (*"After an opponent draws a card, if they have more cards than you, you may draw a card"*). **Strip out decorative type-line flavor intros and non-keyword fluff** (never include prose like *"A Unique Mortal, comely and covetous"* or *"An Exceptional thoroughbred Beast"*—keep only functional keywords and rules text). Never push card effects into footnotes, and do not repeat the full effect bracket on later turns.
   - **Clever Footnote Pacing for Non-Card Terms, Rules & Caster Jargon (`[^1]`):** Instead of interrupting prose flow with parenthetical definitions for every keyword, state change, or caster slang phrase—and instead of spamming footnotes on every single word—apply an **Importance vs. Text Pacing** filter:
     - **What Gets a Footnote:** Only attach a numbered Markdown footnote (`[^1]`, `[^2]`, etc.) on the **first mention** of a genuinely high-impact game mechanic (**Voidwalk**, **Submerge**, **Genesis**, **Deathrite**, **Death's Door**, **Ward**, **Stealth**, **Burrowing**, **Threshold**, **Campaign**, **Vision**), causal board state (**Flooded**, **Rubble**, **disabled**), or non-obvious caster/table jargon (**site hate**, **mana rock**, **tutor**, **silver bullet**, **Z-formation**, **two-for-one**, **win-con**, **kingmaker**).
     - **Pacing Budget (Anti-Clutter Cap):** Target **at most 1–2 footnotes per turn/round paragraph** (and roughly **8–14 footnotes total** across a full replay). Never stack back-to-back footnotes in the same sentence (`word[^1] word[^2]`). If a paragraph already has 2 footnotes, let self-explanatory terms (like *burn*, *ramp*, or *on curve*) ride naturally in context without a footnote.
     - **Skip Footnoting Basics Already Covered in the 30-Second Primer:** Do not footnote basic terms already defined in the Primer unless a specific edge case occurs.
   - **Distinguish Executed Plays from Caster Hypotheticals & Trivia:** Never narrate a caster "what-if" line, declined trigger, or pre-game deck-tech anecdote as an executed play (e.g., if a player declines an optional ability or casters discuss how a static effect *would* interact, explicitly state *"declines to trigger"* or *"would have..."* rather than applying the effect), and omit uncontextualized earlier-round trivia.
   - Immediately below each half-turn/player paragraph, emit standalone card image blocks (verified `references/` Markdown image embeds or `<Image>` tags, separated by `---` dividers) for the **curated key cards introduced on that turn/round** (following Step 2's visual pacing rule).
   - Include **Rules Spotlight** blockquotes at decisive turns/rounds highlighting key mechanics or table rulings.
   - Render a **5x4 Tactical Grid** Markdown table (for *Sorcery*, 5 columns x 4 rows, numbered Sites 1–20 from top-left to bottom-right) or a structured **Zone/Regional Board Snapshot** (for *Flesh and Blood* / *MTG* / *LCGs* / *Oath* / *Arcs*) at key board-state checkpoints (end of Early Game, Mid-Game Swing, and Final Lethal/Coronation State) using directional arrows (`->`, `<-`, `v`, `^`) for movement/pulls, strike indicators for damage, and bracketed status tags (`[Flooded]`, `[Silenced]`, `[Submerged]`, `[Death's Door: 0 Life]`).
6. **Match Momentum & Takeaway:** Close with a concise summary explaining how tempo, table politics, and board control shifted across the game.
7. **Glossary & Jargon Footnotes (`[^1]`):** Immediately after Match Momentum & Takeaway, emit the numbered Markdown footnote definitions (`[^1]: **Term** — Concise 1-sentence plain-English explanation.`) in numerical order so both Gemini chat and HTML rollover exporters can parse them cleanly.
8. **Skill Provenance Marker for Exporters:** Include a single-line provenance marker block at the very end of the report so downstream HTML exporters can reference both skills cleanly: `` `Skill Provenance: game-replay-analyzer -> sorcery-match-exporter` ``

## Gotchas

- **Zero Timestamps in Output:** Never emit `[00:12:34]` timestamp brackets anywhere in the final report. Use timestamps strictly internally during Step 1 to sequence events.
- **Use `< 11 KB` Shards via `browsing:browse`, Master CSV Locally:** When fetching references over web browsing (`browsing:browse`), never rely on a single large CSV over ~12 KB (it will truncate around ~13.6 KB); instead read `references/<game>/INDEX.md` (e.g., `references/oath/INDEX.md`) and fetch only the needed `< 11 KB` shard CSVs in parallel. Treat matched `references/` rows as pre-verified ground truth—no HTTP probing and no `image_agent:fetch_images` re-verification. Only query `image_agent:fetch_images` (`cards.buriedgiant.com` for *Oath*, `curiosa.io` / `fourcores.xyz` for *Sorcery*, `scryfall.com` for *Magic*, `fabrary.net` for *Flesh and Blood*, `dreamborn.ink` for *Lorcana*, `netrunnerdb.com` / `arkhamdb.com` for LCGs) for games without a local index or curated cards absent from the CSV, and omit images cleanly if an unindexed card returns no valid art.
- **Never Guess CDN URLs, Invent `image_tag`s, or Mix Syntax:** Never skip Step 2, never fabricate `image_tag` IDs without calling `image_agent:fetch_images` in the current turn, **never place `image_agent_tag_...` inside Markdown `![...](image_agent_tag_...)` syntax**, and never construct/modify CDN filenames from a card name (e.g., `OATH-263-NF` uses `Devotion%20Oath%20%28NF%29.webp` rather than matching `card_name`). CSV URLs in `references/oath/` and `references/oath_card_index.csv` ship pre-encoded (`%28`/`%29`/`%27`); never emit raw `(` or `)` inside Markdown `![alt](url)` links.
- **CSP-Restricted Chat Surfaces vs. HTML/Canvas Export:** External CDN links (e.g., `cardcdn.buriedgiant.com`) are CORS-open for Canvas/HTML artifacts and downstream exporters (`sorcery-match-exporter`), though plain chat bubbles with strict CSP may hide external Markdown images inline. Always emit clean pre-encoded Markdown embeds with `[Landscape Site]` orientation tags and note HTML/Canvas export when running in chat.
- **Cards Inline (Functional Rules Only), Terms/Jargon in Paced Footnotes:** Always explain new cards' main mechanical effects *inline* in parentheses on first mention—stripping out decorative type-line flavor intros like *"A Unique Mortal, comely and covetous"*—and reserve `[^1]` footnotes for high-impact rules, state changes, and caster slang, capped at **1–2 footnotes per turn/round paragraph** so prose stays crisp and readable.
- **No 3-Act Grouping & No Turn-by-Turn Tables:** Keep the narrative strictly chronological (`Turn 1`, `Turn 2` or `Round 1`, `Round 2`) using clean prose paragraphs and standalone image breaks—never collapse turns into Act sections or turn-by-turn tables.
- **NEVER spend image generation budget:** Never expand or call `image_generation_tool` to create card art. Only embed verified `references/` card URLs or existing web scans returned by `image_agent:fetch_images`; if a card scan is unavailable or off-target, simply omit the image.
- **Never turn caster hypotheticals or declined triggers into executed plays:** Explicitly mark optional triggers a player declines and hypothetical caster commentary as unexecuted so board states stay strictly grounded.
- **Avoid foil scans and off-target art:** Always include `non-foil standard card` (for TCGs) or publisher/database keywords in fallback `image_agent:fetch_images` queries and visually inspect results to reject foil-glare photos or non-game art.
- **Do not use markdown links for card names:** Embedded text hyperlinks (`[Card Name](url)`) clutter copy-pasted text. Use bold plain text (`**Card Name**`) in prose and tables, and standalone verified `references/` Markdown image embeds or `<Image>` tags for visual card art.
- **Always emit site orientation markers:** Include `[Landscape Site]` or `[Rotated Site -90deg]` / `[Rotated Site +90deg]` in `<Image>` captions or Markdown image alt text for landscape cards/sites so downstream HTML exporters can rotate sideways scans cleanly.
- **Respect LMDX syntax:** Keep every `<Image>` tag and standalone Markdown image embed at the start of its own line with flat structure and no `<` or `>` characters inside prose or table cells.
