# game-replay-builder

Shareable **Game Replay Analyzer** skill (`SKILL.md` + bundled *Oath* card art indices) for turning YouTube TCG, LCG, and board-game playthroughs into chronological, newcomer-friendly reports and interactive HTML pages (Google Sites embed ready).

## 1-Click Skill Download (Bundled with All 570 Oath Cards)

**Direct Download:** [`game-replay-analyzer.zip`](https://github.com/TristonAttridge/game-replay-builder/raw/main/dist/game-replay-analyzer.zip)

The `.zip` package is self-contained (zero external GitHub URL fetching or Google Drive permissions required) and passes Gemini / Chrome / Claude / ChatGPT skill import validation:

- `game-replay-analyzer/SKILL.md` — full replay analyzer instructions
- `game-replay-analyzer/references/oath/INDEX.md` — sharded Oath manifest
- `game-replay-analyzer/references/oath/*.csv` — all 9 `< 8.5 KB` Oath shards covering all **570** non-Clockwork English *Oath* cards (Base Game + *New Foundations*) with pre-verified `card_id`, `orient` (`P`/`L`/`S`), and pre-encoded CDN image URLs

---

## Installation & Updating

### Gemini Web (`gemini.google.com`)
1. **Download** [`game-replay-analyzer.zip`](https://github.com/TristonAttridge/game-replay-builder/raw/main/dist/game-replay-analyzer.zip).
2. Open [`gemini.google.com`](https://gemini.google.com) → **Customize** (or **Settings**) → **Skills**.
3. **First-time install:** Click **Create** → **Upload** and select `game-replay-analyzer.zip`.
4. **Updating an existing install:** On the Skills page, open **More (⋮)** on `game-replay-analyzer` → **Replace skill** and upload the new `game-replay-analyzer.zip`. *(Important: updating bundled reference files requires **Replace skill** rather than editing instructions in chat.)*
5. **Sharing with others:** Either send them the direct `.zip` link above, or click **Share** on the skill inside Gemini's Skills page.

### Gemini in Chrome (`chrome://skills`)
1. Open `chrome://skills` → **Create** → **Upload file**.
2. Select `game-replay-analyzer.zip` (unzipped `game-replay-analyzer/` folder also works).

### Claude, ChatGPT, Copilot & CLI Agents
- **Web apps (Claude / ChatGPT / Copilot):** Upload `game-replay-analyzer.zip` under **Settings → Skills**. *(For Claude, rename `.zip` to `.skill` only if your UI expects `.skill`, or upload the `.zip` directly.)*
- **CLI agents (Gemini CLI / Claude Code / Codex):** Unzip `game-replay-analyzer.zip` into `~/.gemini/skills/` or `~/.claude/skills/`.

### Optional Google Drive Fallback
If you prefer syncing reference files via Google Drive (or run an older skill without bundled files), upload [`references/oath/`](references/oath/) into a Google Drive folder at `game-replay-builder/references/oath/`. The skill checks **bundled skill files → Google Drive → local/uploaded files → direct URL fetch (if enabled)**.

---

## Prompts to Use

### Two-Turn Mode (Recommended for 2–4+ Hour Board-Game VODs & HTML / Google Sites Export)

Splitting into two turns keeps CSV data out of Turn 1 so long-VOD endgame recall stays sharp, then lets Turn 2 hydrate every card mention and gallery card into a self-contained HTML page.

#### Turn 1 Prompt (Transcript Grounding + Full Card List)
```text
Use my saved `game-replay-analyzer` skill in **Two-Turn Mode — execute Turn 1 ONLY** on this Oath playthrough:
[PASTE YOUTUBE VIDEO URL]

Turn 1 requirements:
- Do NOT read any `references/` CSV shards yet and do NOT emit any card images, `<Image>` tags, or image URLs.
- Run the Endgame Grounding Check on the final 25–30% of the transcript first, and verify exact player name spellings and game/chronicle numbering against the video title.
- Output every required section in full: Skill Diagnostic Pass, 30-Second Newcomer Primer, Match Cheat Sheet Table, Faction/Role & Legacy Tracker, complete consecutive `Round 1`–`Round N` play-by-play with explicit per-seat bullets (`- **Round N (Player — Role):**`), Board Checkpoints, Match Momentum & Takeaway, full Glossary (`8–14` paced footnotes), and Skill Provenance.
- Only include verbatim table-talk quotes when genuinely quippy/memorable (omit dry factual statements).
- End with the **Card Art & Hover-Link List**, split into:
  1. **Featured Gallery Cards:** 2–4 key cards per round (~16–28 total, max 2 in Round 1, reserving 2–3+ slots for the final two rounds).
  2. **Additional Mentioned Cards:** every other named card, site, relic, edifice, banner, setup, or legacy mentioned in the prose.
```

#### Turn 2 Prompt (Bundled Shard Hydration + Interactive HTML Export)
```text
Now execute **Two-Turn Mode — Turn 2 (Active-Shard Hydration & HTML/Canvas Export)** using my saved `game-replay-analyzer` skill.

Turn 2 requirements:
- Load `references/oath/INDEX.md` and all needed active `< 8.5 KB` Oath CSV shards from the skill's bundled `references/` files first (falling back to Google Drive `game-replay-builder/references/oath/` if needed)—do NOT rely on web search or external raw GitHub URL fetches. Skip `oath_base_game_only.csv` for New Foundations.
- Reconcile and fix any Turn 1 speech-to-text card typos against the CSV before linking (e.g., `Ancient Bloodlines` -> `Ancient Bloodline`, `Breaker of Banners` -> `Banner Breakers`, `Salty Earth` -> `Salt the Earth (NF)`), and verify `card_type` from the matched shard (so Denizens like `Bog` are never labeled Sites).
- Export a single self-contained HTML page (Google Sites full-page-embed friendly) that:
  1. Preserves **every** Turn 1 section in full (including Match Cheat Sheet, Faction Tracker, Board Checkpoints, Match Momentum, full `8–14` footnote Glossary, and Skill Provenance).
  2. Renders **2–4 featured gallery cards per round** in a compact responsive 2–4 column horizontal grid (`align-items: start`, `width: 100%; height: auto; object-fit: contain`, `loading="lazy"`), each clickable to `https://cards.buriedgiant.com/card/<card_id>` (`target="_blank" rel="noopener"`), with CSS orientation classes (`orient-p`/`orient-l`/`orient-s`) copied verbatim from CSV `orient` (`P`/`L`/`S`) and raw `[Landscape Site]` markers stripped from visible captions.
  3. Wraps **every verified card mention** in the prose (first and repeat mentions) in `<a class="card-link" href="https://cards.buriedgiant.com/card/<card_id>" target="_blank" rel="noopener" data-card-id="<card_id>">`, backed by a compact `CARD_INDEX` JS object and **one shared lightweight floating hover-preview card-art popover** that lazy-loads `img` on `mouseenter`/`focus`, matches CSV `P`/`L`/`S` aspect ratio, and auto-flips cleanly inside the viewport/iframe.
  4. Renders footnotes cleanly as HTML pills (`[1]`, `[2]`, never raw `[^1]` in the footer Glossary) with downward/auto-flipping hover tooltips, and URL-encodes `#` (`%23` or `encodeURIComponent`) in any `data:image/svg+xml` image-error fallback.
```

*(Add `"Render the final HTML in Canvas"` to the end of Turn 2 if you want Gemini to open it directly in Canvas.)*

### Single-Turn Mode Prompt (Shorter TCG Matches: Sorcery, FaB, MTG, Lorcana, LCGs)
```text
Use my saved `game-replay-analyzer` skill in Single-Turn Mode to analyze this match:
[PASTE YOUTUBE VIDEO URL]

Shortlist 8–14 key cards (1–2 per turn), resolve card art via bundled `references/` first (or `image_agent:fetch_images` fallback if unindexed), include a 5x4 grid / board checkpoints, inline rules on first card mention, and paced footnotes.
```

---

## Rebuilding & Repackaging (Maintainers)

Whenever Buried Giant adds new cards or you update [`skills/game-replay-analyzer/SKILL.md`](skills/game-replay-analyzer/SKILL.md):

```bash
# 1. Refresh Oath card indices and sync real shard files into skills/game-replay-analyzer/references/oath/
python3 scripts/build_oath_index.py

# 2. Validate frontmatter/sync/constraints and rebuild dist/game-replay-analyzer.zip
python3 scripts/package_skill.py
```
