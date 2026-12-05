\---

name: game-replay-analyzer

description: Analyze TCG, LCG, and card-driven board game video replays (Sorcery: Contested Realm, Flesh and Blood, Magic: The Gathering, Lorcana, Netrunner, Arkham Horror LCG, Oath: Chronicles of Empire \& Exile / New Foundations, Arcs, Pax Pamir) using strict turn-by-turn or round-by-round narrative play-by-play, a 30-second newcomer primer, modular game adapters, inline bracketed card effects on first mention, selective non-cluttering footnotes for high-impact rules and caster jargon, dedicated card database image retrieval, and game-native board checkpoints.

\---



\# Game Replay Analyzer



Analyze collectible card game (TCG/LCG) and card-driven board game video replays (\*Sorcery: Contested Realm\*, \*Flesh and Blood\*, \*Magic: The Gathering\*, \*Lorcana\*, \*Netrunner\*, \*Arkham Horror LCG\*, \*Oath: Chronicles of Empire \& Exile / New Foundations\*, \*Arcs\*, \*Pax Pamir\*) by gating tool-call budget upfront, scoring transcript information density, onboarding new viewers with a 30-second primer, explaining every new card's main rules text inline in parenthetical brackets on first mention (omitting flavor/type-line filler), \*\*selectively footnoting (`\[^1]`) high-impact game terms, board state changes, and caster/table jargon based on importance vs. text pacing (never cluttering a paragraph with too many footnotes at once)\*\*, \*\*checking dedicated official/community card databases first when batch-fetching card artwork\*\*, delivering a clean timestamp-free turn-by-turn or round-by-round narrative breakdown, and reconstructing game-native board checkpoints.



\## When to Use



&#x20; - The user shares a YouTube video or stream of a TCG, LCG, or card-driven board game match/playthrough and asks for a play-by-play summary, turn-by-turn or round-by-round breakdown, or tactical recap.

&#x20; - The user wants a clean, readable replay report without timestamp clutter, where card effects appear inline on first mention, key rules/caster jargon are tucked into paced footnotes, and card art is pulled from dedicated card databases.



\## Workflow



\### Step 0: Tool-Call Budget, Input Gate \& Modular Game Adapter



Each assistant turn has a limited number of sequential tool-call rounds (typically \~4-5 rounds, where expanding the skill already uses Round 1). A complete replay report with verified card art requires at least \*\*2 dedicated rounds\*\* after locating the video: one round to fetch/inspect the transcript (`youtube:get\_video\_information`) and one round to batch-fetch and visually inspect card images (`image\_agent:fetch\_images`).



Before starting a full report, evaluate the user's input:



1\.  \*\*No Direct YouTube URL Provided (Vague Search Request):\*\*

&#x20;   

&#x20;     - Run \*\*at most ONE\*\* `youtube:search` call (you may batch 2-3 search queries in parallel in that single round) to identify candidate match/playthrough videos.

&#x20;     - \*\*STOP and ask the user to confirm before generating the report:\*\* Present the top 2-3 matching videos (title, channel, duration, URL) and ask the user to pick one (or paste a specific URL/timestamp) so the next turn has its full tool-call budget dedicated to transcript analysis and card image retrieval. Do \*\*not\*\* kick off a partial text-only report in the search turn.



2\.  \*\*Direct URL to a Long Multi-Hour VOD (over 2 hours) Without a Match Timestamp:\*\*

&#x20;   

&#x20;     - Do \*\*not\*\* spend multiple sequential rounds fishing blindly through a 6-11 hour stream if it will starve the image-retrieval round.

&#x20;     - Make \*\*1\*\* targeted `youtube:get\_video\_information` call to check for match/game boundaries. If the target match is not immediately located in that single round, pause and ask the user for the approximate timestamp or player/faction names (or offer to analyze the opening feature game found in that call) rather than writing an incomplete report without card art.



3\.  \*\*Direct URL to a Single Match/Game Replay (or VOD with Known Timestamps):\*\*

&#x20;   

&#x20;     - Proceed directly to Step 1 in Round 2, leaving Round 3+ open for the mandatory batched `image\_agent:fetch\_images` call, and activate the matching \*\*Game Adapter\*\*:

&#x20;         - \*Sorcery: Contested Realm:\* 5x4 Site Grid (Mana + elemental Threshold), 20-life Avatars, spatial adjacency across Surface/Subsurface/Void, and \*\*Death's Door\*\* at 0 life.

&#x20;         - \*Flesh and Blood:\* 20/40-life Heroes, Pitch/Resources, Combat Chain, Equipment/Weapons, Arsenal, Go Again/Dominate.

&#x20;         - \*Magic / Lorcana / LCGs (Netrunner, Arkham Horror):\* Life/Lore/Agenda/Doom totals, Mana/Ink/Credits/Resources, Battlefield/Servers/Locations, Stack/Interaction windows.

&#x20;         - \*Card-Driven Board Games (Oath, Arcs, Pax Pamir, Dune: Imperium):\* Multi-player round structure (`Round 1`, `Round 2`, etc.), faction/role asymmetry, core currencies (Favor/Secrets, Spice/Solari, Rupees), regional map grids, and post-game Chronicle/Legacy mutations.



\### Step 1: Fetch Transcript and Run Diagnostic Gate



1\.  Retrieve the video metadata and timestamped transcript using `youtube:get\_video\_information` (set `fetch\_audio\_video\_tokens=false` first to evaluate transcript quality fast).



2\.  Locate the target match/game window using timestamps internally (look for opening mulligans/setup, avatar/faction reveals, `"GG"`, or coronation/scoring ceremonies) so you know exact turn/round order and can anchor backward reconstructions—\*\*but do NOT print `\[HH:MM:SS]` timestamps in the final report\*\*.



3\.  Score the transcript across five diagnostic signals before writing the report:

&#x20;   

&#x20;     - \*\*Caster / Table Density:\*\* Do players or casters name specific cards, life/resource totals, and legal interactions, or is gameplay background noise?

&#x20;     - \*\*Spatial Grounding:\*\* Do players/casters call out numbered grid squares (`"site 14"`), named map regions/sites (`"Narrow Pass"`, `"Shrouded Wood"`), or lane adjacency?

&#x20;     - \*\*Broadcast Continuity:\*\* Is coverage continuous from Turn/Round 1 to the end, or are there mid-game breaks and cutaways that create state jumps?

&#x20;     - \*\*Dedicated Card Database \& Art Availability:\*\* Does the game have an indexed official or community card library (`cards.buriedgiant.com` for \*Oath\*, `curiosa.io` / `fourcores.xyz` for \*Sorcery\*, `scryfall.com` for \*Magic\*, `fabrary.net` for \*Flesh and Blood\*, `dreamborn.ink` for \*Lorcana\*, `netrunnerdb.com` / `arkhamdb.com` for LCGs) with indexed artwork for the set/expansion played?

&#x20;     - \*\*Image Orientation \& Edition:\*\* Can clean, standard \*\*non-foil\*\* card/site renders be retrieved cleanly (avoiding foil-glare photos or rotated scans)?



4\.  Select one of three reporting modes and state the selected mode plus confidence level at the top of the report:

&#x20;   

&#x20;     - \*\*Mode A (High-Confidence Tactical Play-by-Play):\*\* Dense card, resource/life, and spatial coordinate callouts with continuous coverage. Deliver strict turn-by-turn or round-by-round narrative, curated inline card images, and exact game-native board snapshots.

&#x20;     - \*\*Mode B (Turn-by-Turn / Round-by-Round Narrative + Reconstructed Boards):\*\* Strong card and resource/life callouts, but sparse coordinates or brief broadcast breaks. Deliver strict chronological narrative, curated inline card images, and board snapshots explicitly labeled as \*logical reconstructions\* based on spatial rules.

&#x20;     - \*\*Mode C (High-Level Narrative Summary):\*\* Casual banter with sparse card mentions. Deliver a high-level turn/round summary of key moments and note that visual frame inspection (`fetch\_audio\_video\_tokens=true`) is needed for exact board states.



\### Step 2: HARD PRE-GENERATION GATE - Dedicated Card Database Check \& Batch Art Retrieval



\*\*CRITICAL: DO NOT generate any part of the match report until `image\_agent:fetch\_images` has actually been called and returned in the current turn's tool history.\*\*



\*\*MANDATORY SELF-CHECK BEFORE EMITTING ANY `<Image>` TAG:\*\*



&#x20; - Verify that `image\_agent:fetch\_images` was explicitly executed in your current turn's tool calls.

&#x20; - Copy the exact `image\_tag` string returned in the `image\_agent:fetch\_images` response (`image\_agent\_tag\_...`).

&#x20; - \*\*NEVER guess, invent, or reuse `image\_tag` IDs from memory or earlier turns.\*\* If `image\_agent:fetch\_images` was not called or did not return a valid `image\_tag` for a card, omit that `<Image>` tag completely rather than emitting a broken tag.



Because every newly mentioned card receives an inline bracketed effect explanation (`\*\*Card Name\*\* (\*\[...]\*)`), embedding an `<Image>` for every mundane filler card or vanilla token adds vertical bloat without helping the reader. Instead, curate the image batch deliberately:



1\.  \*\*Normalize Card Names First:\*\* Immediately after reading the transcript in Step 1, normalize phonetic transcript misspellings to official card titles (for example, `"Ring of Morana"` -> `Ring of Morrigan`, `"Wizards Conclave"` -> `Wizards' Conclave`). Omit ungrounded or out-of-context side-game references.



2\.  \*\*Select Cards Worth an `<Image>` Insert (Curated Visual Pacing Rule):\*\*

&#x20;   

&#x20;     - \*\*ALWAYS include:\*\* Players' \*\*Avatars / Heroes / Identities\*\* (plus any shifted masks for \*\*Imposter\*\* and any signature cards explicitly named on an Avatar's text).

&#x20;     - \*\*ALWAYS include:\*\* \*\*Key turning-point cards and pivotal interactions\*\* (major threats, sweepers, combo pieces, Relics/Visions, game-winning finishers, and signature sites/locations that shape board geometry).

&#x20;     - \*\*Visual Pacing Anchor:\*\* In 2-player TCG/LCG matches, include \*\*1–2\*\* `<Image>` inserts per turn highlighting the turn's defining card or interaction. In multi-player board games, include \*\*1–2\*\* `<Image>` inserts per round for the round's pivotal Denizen, Relic, Edifice, or Vision.

&#x20;     - \*\*SKIP images for:\*\* Generic/vanilla tokens (such as basic \*\*Skeleton\*\*, \*\*Foot Soldier\*\*, or \*\*Bandit\*\* tokens) and minor utility cantrips or routine early site drops that do not drive a pivotal board swing. Their inline bracketed effect callout in the prose is sufficient.



3\.  \*\*Target Dedicated Card Databases First (`image\_agent:fetch\_images`):\*\*

&#x20;   

&#x20;     - Check whether the detected game has a dedicated card database (`cards.buriedgiant.com` for \*Oath: Chronicles of Empire and Exile / New Foundations\*, using card IDs like `OATH-xxx-NF` or card names with `cards.buriedgiant.com` / `Oath`; `curiosa.io` / `fourcores.xyz` for \*Sorcery\*; `scryfall.com` for \*Magic\*; `fabrary.net` for \*Flesh and Blood\*; `dreamborn.ink` for \*Lorcana\*; `netrunnerdb.com` / `arkhamdb.com` for LCGs).

&#x20;     - Call `image\_agent:fetch\_images` \*\*once\*\* with `needs\_visual\_inspection=true` and a `queries` array tailored to pull clean digital renders from those card libraries:

&#x20;         - For TCGs/LCGs: `"<Official Card Name> <Game Name> non-foil standard card"` (e.g., `"Atlantean Fate Sorcery Contested Realm non-foil standard card"`).

&#x20;         - For \*Oath\* (`cards.buriedgiant.com`): `"<Official Card Name> Oath cards.buriedgiant.com"` or `"<Official Card Name> Oath Chronicles of Empire and Exile card"`.

&#x20;     - Visually inspect the returned images to verify they depict actual card artwork matching the card title, rejecting foil-glare photos, diagonal/angled table photos, or off-target characters. If a newly released expansion card is not yet indexed in the database and returns no valid card image, cleanly omit its `<Image>` tag rather than forcing a bad image.



4\.  \*\*Map \& Embed Strictly by `image\_tag`:\*\*

&#x20;   

&#x20;     - Build a lookup map pairing each selected card name to its exact returned `image\_tag` string and visual orientation state.

&#x20;     - NEVER output raw Markdown image URLs (`!\[Card](https://...)`), NEVER fabricate `image\_tag` strings, and NEVER call `image\_generation\_tool`.

&#x20;     - Embed each selected card's `<Image>` block once - immediately after the turn/round paragraph (or Avatar/Faction tracker entry) where that card first appears - separated by `---` dividers.



5\.  \*\*Orientation Marker for Landscape Cards \& Sorcery Sites:\*\*

&#x20;   

&#x20;     - Whenever a landscape card (such as a \*Sorcery\* Site or horizontal board-game card) is embedded, \*\*always tag its orientation explicitly in the `caption` attribute\*\* so downstream exporters (like HTML export) can automatically rotate sideways scans:

&#x20;         - Horizontal/landscape scan: include `\[Landscape Site]` in the caption.

&#x20;         - Sideways vertical scan (90 degrees rotated): include `\[Rotated Site -90deg]` (or `\[Rotated Site +90deg]` if clockwise) in the caption.



\### Backward Reconstruction \& Finishing Clarity



When commentary or camera framing leaves a player's actions on Turn/Round X ambiguous - or when the final sequence/scoring is abrupt or unclear in the transcript:



1\.  \*\*Anchor Forward:\*\* Identify the earliest subsequent turn/round in the transcript where the resulting site, unit position, life/resource total, or card state is confirmed.

2\.  \*\*Work Backward via Rules:\*\* Use game-native spatial adjacency, placement rules, action timing, and resource availability to narrow down what must have happened on Turn/Round X.

3\.  \*\*Label Clearly as "Likely":\*\* Write \*"Likely \[inferred play] (inferred from Turn/Round Y: \[rule or board evidence])."\* Never present a backward inference as an observed fact if it wasn't explicitly called out.

4\.  \*\*Clarify Abrupt / Unclear Endings:\*\* When the transcript cuts to a concession or skips exact damage/combat math on the final turn/round, explicitly note what is observed versus what is inferred/unresolved about how lethal or victory pressure unfolded.



\### Step 3: Structure the Replay Report (Strict Chronological Narrative Layout)



Organize the report using this layout (only after Step 2 is complete) - \*\*do NOT group turns into 3 Acts, do NOT use turn-by-turn tables, and do NOT include `\[HH:MM:SS]` timestamp callouts anywhere in the output\*\*:



1\.  \*\*Skill Diagnostic Pass:\*\* Briefly note the detected game system, match/campaign coverage, selected Mode (A, B, or C), and transcript confidence.

2\.  \*\*Newcomer's 30-Second Primer:\*\* 4 crisp bullets explaining the detected game's \*\*Win Condition\*\*, \*\*Resources\*\*, \*\*Core Zones\*\*, and \*\*Signature Mechanic\*\* so first-time viewers understand the fundamentals before diving in.

3\.  \*\*Match Cheat Sheet Table:\*\* A compact 3-row summary mapping \*\*Phase (Early / Mid / Late Game)\*\*, \*\*Key Turning Point Card(s)\*\*, \*\*Tactical Impact on the Board\*\*, and \*\*Life / Regime / Score Totals\*\*.

4\.  \*\*Avatar / Hero / Faction \& Collection Tracker:\*\* Identify all players' Avatars, Heroes, or Factions/Roles (with their `<Image>` embeds), \*\*explaining what each Avatar/Faction does (with inline bracketed rules text on first mention) and how its gameplan/playstyle plays out\*\*, including any signature cards or legacies. If a player pilots \*\*Imposter\*\*, list each mask burned from their 10-card side Collection in chronological order, noting when each mask was equipped and knocked off.

5\.  \*\*Strict Turn-by-Turn or Round-by-Round Play-by-Play (Prose + Visual Anchors):\*\*

&#x20;     - Break the replay down \*\*individually turn by turn\*\* (`### Turn 1 - \[Player A] (Play) \& \[Player B] (Draw)`) for 2-player TCG/LCG matches, or \*\*individually round by round\*\* (`### Round 1 - \[Key Theme]`) for multi-player board games. \*\*Never lump multiple turns/rounds together into Acts or multi-turn summary tables.\*\*

&#x20;     - Within each turn/round, separate each player's actions (`\*\*Turn X (Player A):\*\*` or `\*\*Round X (Player Name — Role):\*\*`) with \*\*clean prose—NO `\[HH:MM:SS]` timestamps\*\*, preceded by a compact status line showing Life/Regime, Resources/Sites, and key board state changes.

&#x20;     - \*\*Card Rules ALWAYS Inline on First Mention (Mechanical Text Only):\*\* Every time a notable card (Avatar, Minion, Denizen, Spell, Aura, Artifact, Relic, Edifice, Vision, or non-basic Site) is introduced for the \*\*first time\*\* in the prose, immediately call out \*\*only its main rules text or core mechanical effect\*\* inline in italics/parentheses—for example: \*\*Troll Bridge\*\* (\*"The first time a lone enemy enters here each turn, strike it unless they discard a card"\*) or \*\*Queen of Midland\*\* (\*"After an opponent draws a card, if they have more cards than you, you may draw a card"\*). \*\*Strip out decorative type-line flavor intros and non-keyword fluff\*\* (never include prose like \*"A Unique Mortal, comely and covetous"\* or \*"An Exceptional thoroughbred Beast"\*—keep only functional keywords and rules text). Never push card effects into footnotes, and do not repeat the full effect bracket on later turns.

&#x20;     - \*\*Clever Footnote Pacing for Non-Card Terms, Rules \& Caster Jargon (`\[^1]`):\*\* Instead of interrupting prose flow with parenthetical definitions for every keyword, state change, or caster slang phrase—and instead of spamming footnotes on every single word—apply an \*\*Importance vs. Text Pacing\*\* filter:

&#x20;         - \*\*What Gets a Footnote:\*\* Only attach a numbered Markdown footnote (`\[^1]`, `\[^2]`, etc.) on the \*\*first mention\*\* of a genuinely high-impact game mechanic (\*\*Voidwalk\*\*, \*\*Submerge\*\*, \*\*Genesis\*\*, \*\*Deathrite\*\*, \*\*Death's Door\*\*, \*\*Ward\*\*, \*\*Stealth\*\*, \*\*Burrowing\*\*, \*\*Threshold\*\*, \*\*Campaign\*\*, \*\*Vision\*\*), causal board state (\*\*Flooded\*\*, \*\*Rubble\*\*, \*\*disabled\*\*), or non-obvious caster/table jargon (\*\*site hate\*\*, \*\*mana rock\*\*, \*\*tutor\*\*, \*\*silver bullet\*\*, \*\*Z-formation\*\*, \*\*two-for-one\*\*, \*\*win-con\*\*, \*\*kingmaker\*\*).

&#x20;         - \*\*Pacing Budget (Anti-Clutter Cap):\*\* Target \*\*at most 1–2 footnotes per turn/round paragraph\*\* (and roughly \*\*8–14 footnotes total\*\* across a full replay). Never stack back-to-back footnotes in the same sentence (`word\[^1] word\[^2]`). If a paragraph already has 2 footnotes, let self-explanatory terms (like \*burn\*, \*ramp\*, or \*on curve\*) ride naturally in context without a footnote.

&#x20;         - \*\*Skip Footnoting Basics Already Covered in the 30-Second Primer:\*\* Do not footnote basic terms already defined in the Primer unless a specific edge case occurs.

&#x20;     - \*\*Distinguish Executed Plays from Caster Hypotheticals \& Trivia:\*\* Never narrate a caster "what-if" line, declined trigger, or pre-game deck-tech anecdote as an executed play (e.g., if a player declines an optional ability or casters discuss how a static effect \*would\* interact, explicitly state \*"declines to trigger"\* or \*"would have..."\* rather than applying the effect), and omit uncontextualized earlier-round trivia.

&#x20;     - Immediately below each half-turn/player paragraph, emit standalone `<Image>` blocks (separated by `---`) for the \*\*curated key cards introduced on that turn/round\*\* (following Step 2's visual pacing rule).

&#x20;     - Include \*\*Rules Spotlight\*\* blockquotes at decisive turns/rounds highlighting key mechanics or table rulings.

&#x20;     - Render a \*\*5x4 Tactical Grid\*\* Markdown table (for \*Sorcery\*, 5 columns x 4 rows, numbered Sites 1-20 from top-left to bottom-right) or a structured \*\*Zone/Regional Board Snapshot\*\* (for \*Flesh and Blood\* / \*MTG\* / \*LCGs\* / \*Oath\* / \*Arcs\*) at key board-state checkpoints (end of Early Game, Mid-Game Swing, and Final Lethal/Coronation State) using directional arrows (`->`, `<-`, `v`, `^`) for movement/pulls, strike indicators for damage, and bracketed status tags (`\[Flooded]`, `\[Silenced]`, `\[Submerged]`, `\[Death's Door: 0 Life]`).

6\.  \*\*Match Momentum \& Takeaway:\*\* Close with a concise summary explaining how tempo, table politics, and board control shifted across the game.

7\.  \*\*Glossary \& Jargon Footnotes (`\[^1]`):\*\* Immediately after Match Momentum \& Takeaway, emit the numbered Markdown footnote definitions (`\[^1]: \*\*Term\*\* — Concise 1-sentence plain-English explanation.`) in numerical order so both Gemini chat and HTML rollover exporters can parse them cleanly.

8\.  \*\*Skill Provenance Marker for Exporters:\*\* Include a single-line provenance marker block at the very end of the report so downstream HTML exporters can reference both skills cleanly: `` `Skill Provenance: game-replay-analyzer -> sorcery-match-exporter` ``



\## Gotchas



&#x20; - \*\*Zero Timestamps in Output:\*\* Never emit `\[00:12:34]` timestamp brackets anywhere in the final report. Use timestamps strictly internally during Step 1 to sequence events.

&#x20; - \*\*Dedicated Card Databases First:\*\* Always query official/community card databases (`cards.buriedgiant.com` for \*Oath\*, `curiosa.io` / `fourcores.xyz` for \*Sorcery\*, `scryfall.com` for \*Magic\*, `fabrary.net` for \*Flesh and Blood\*, `dreamborn.ink` for \*Lorcana\*, `netrunnerdb.com` / `arkhamdb.com` for LCGs) in `image\_agent:fetch\_images` before generic web searches, and omit `<Image>` tags cleanly if a brand-new expansion card has no indexed artwork.

&#x20; - \*\*Cards Inline (Functional Rules Only), Terms/Jargon in Paced Footnotes:\*\* Always explain new cards' main mechanical effects \*inline\* in parentheses on first mention—stripping out decorative type-line flavor intros like \*"A Unique Mortal, comely and covetous"\*—and reserve `\[^1]` footnotes for high-impact rules, state changes, and caster slang, capped at \*\*1–2 footnotes per turn/round paragraph\*\* so prose stays crisp and readable.

&#x20; - \*\*No 3-Act Grouping \& No Turn-by-Turn Tables:\*\* Keep the narrative strictly chronological (`Turn 1`, `Turn 2` or `Round 1`, `Round 2`) using clean prose paragraphs and standalone `<Image>` breaks - never collapse turns into Act sections or turn-by-turn tables.

&#x20; - \*\*NEVER skip Step 2 or hallucinate `image\_tag` strings:\*\* Never start writing the report before `image\_agent:fetch\_images` has returned in the current turn, never invent `image\_tag` IDs, and never fall back to `!\[Card](https://...)` links from memory.

&#x20; - \*\*NEVER spend image generation budget:\*\* Never expand or call `image\_generation\_tool` to create card art. Only embed existing web scans returned by `image\_agent:fetch\_images`; if a card scan is unavailable or off-target, simply omit the image.

&#x20; - \*\*Never turn caster hypotheticals or declined triggers into executed plays:\*\* Explicitly mark optional triggers a player declines and hypothetical caster commentary as unexecuted so board states stay strictly grounded.

&#x20; - \*\*Avoid foil scans and off-target art:\*\* Always include `non-foil standard card` (for TCGs) or publisher/database keywords in `image\_agent:fetch\_images` queries and visually inspect results to reject foil-glare photos or non-game art.

&#x20; - \*\*Do not use markdown links for card names:\*\* Embedded hyperlinks (`\[Card Name](url)`) clutter copy-pasted text. Use bold plain text (`\*\*Card Name\*\*`) in prose and tables, and `<Image>` tags for visual card art.

&#x20; - \*\*Always emit site orientation markers:\*\* Include `\[Landscape Site]` or `\[Rotated Site -90deg]` / `\[Rotated Site +90deg]` in `<Image>` captions for landscape cards/sites so downstream HTML exporters can rotate sideways scans cleanly.

&#x20; - \*\*Respect LMDX syntax:\*\* Keep every `<Image>` tag at the start of its own line with flat structure and no `<` or `>` characters inside prose or table cells.

