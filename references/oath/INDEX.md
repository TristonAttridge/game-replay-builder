# Oath Card Art Index

Sharded index of all **570** non-Clockwork English *Oath* cards (`Base Game` + `New Foundations`). Every shard is `< 11 KB` so web browsing reads all rows untruncated.

- Columns: `card_id,card_name,card_type,set_or_pool,orientation,image_url` (`card_url`: `https://cards.buriedgiant.com/card/<card_id>`)
- `image_url` pre-encodes `%28`, `%29`, `%27`, `%20` for Markdown embeds; tag `landscape` rows `[Landscape Site]`.

| File | Coverage | Rows | Size | Raw URL |
|---|---|---:|---:|---|
| `oath_visions_sites_banners.csv` | Visions, Oathkeeper Goals, Banners, Sites, Reliquary | 76 | 10.3 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_visions_sites_banners.csv |
| `oath_relics.csv` | Relics | 69 | 9.2 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_relics.csv |
| `oath_edifices.csv` | Edifices | 72 | 10.2 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_edifices.csv |
| `oath_legacies_chronicle.csv` | Legacies, Chronicle, Setup | 62 | 9.1 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_legacies_chronicle.csv |
| `oath_denizens_a_d.csv` | Denizens (A–D) | 74 | 8.8 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_denizens_a_d.csv |
| `oath_denizens_e_l.csv` | Denizens (E–L) | 68 | 8.0 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_denizens_e_l.csv |
| `oath_denizens_m_r.csv` | Denizens (M–R) | 61 | 7.3 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_denizens_m_r.csv |
| `oath_denizens_s_z.csv` | Denizens (S–Z) | 88 | 10.5 KB | https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath/oath_denizens_s_z.csv |
