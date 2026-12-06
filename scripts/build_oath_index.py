#!/usr/bin/env python3
"""Build master and sharded Oath card indices from Buried Giant's official catalog."""

from __future__ import annotations

import csv
import io
import json
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

CARDS_JSON_URL = "https://cardcdn.buriedgiant.com/cards.min.json"
RAW_BASE_URL = "https://raw.githubusercontent.com/TristonAttridge/game-replay-builder/main/references/oath"

REPO_ROOT = Path(__file__).resolve().parent.parent
REFERENCES_DIR = REPO_ROOT / "references"
MASTER_CSV_PATH = REFERENCES_DIR / "oath_card_index.csv"
SHARD_DIR = REFERENCES_DIR / "oath"
INDEX_MD_PATH = SHARD_DIR / "INDEX.md"
SKILL_DIR = REPO_ROOT / "skills" / "game-replay-analyzer"
SKILL_REFERENCES_DIR = SKILL_DIR / "references"
SKILL_OATH_SHARD_DIR = SKILL_REFERENCES_DIR / "oath"

MASTER_FIELDS = [
    "card_id",
    "card_name",
    "card_type",
    "set_or_pool",
    "orientation",
    "card_url",
    "image_url",
]

SHARD_FIELDS = [
    "card_id",
    "card_name",
    "orient",
    "image_url",
]

ORIENT_CODE = {
    "portrait": "P",
    "landscape": "L",
    "square": "S",
}

CARD_TYPE_PRIORITY = [
    "Vision",
    "Oathkeeper Goal",
    "Banner",
    "Site",
    "Relic",
    "Edifice",
    "Legacy",
    "Setup",
    "Chronicle",
    "Reliquary",
]

ALPHA = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


def fetch_cards_json(url: str = CARDS_JSON_URL) -> list:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 403:
            raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "20", url])
            return json.loads(raw.decode("utf-8"))
        raise


def decode_compress_json(payload: list) -> list[dict]:
    values, root_key = payload
    memo: dict[str, object] = {}

    def s_to_int(token: str) -> int:
        val = 0
        for ch in token:
            val = val * 62 + ALPHA.index(ch)
        return val

    def dec(key: object) -> object:
        if isinstance(key, int):
            return key
        assert isinstance(key, str)
        if key in memo:
            return memo[key]
        raw = values[s_to_int(key)]
        if isinstance(raw, str):
            if raw.startswith("a|"):
                res: object = [dec(k) for k in raw[2:].split("|") if k]
            elif raw.startswith("o|"):
                parts = raw[2:].split("|")
                keys = dec(parts[0])
                assert isinstance(keys, list)
                res = {k: dec(v) for k, v in zip(keys, parts[1:])}
            elif raw.startswith("b|"):
                res = raw == "b|T"
            elif raw.startswith("n|"):
                res = float(raw[2:])
            elif raw.startswith("s|"):
                res = raw[2:]
            else:
                res = raw
        else:
            res = raw
        memo[key] = res
        return res

    result = dec(root_key)
    assert isinstance(result, list)
    return result


def encode_markdown_url(url: str) -> str:
    return (
        url.replace(" ", "%20")
        .replace("(", "%28")
        .replace(")", "%29")
        .replace("'", "%27")
    )


def infer_card_type(card: dict) -> str:
    tags = set(card.get("tags") or [])
    for tag in CARD_TYPE_PRIORITY:
        if tag in tags:
            return tag
    return "Denizen"


def infer_set_or_pool(card: dict) -> str:
    tags = set(card.get("tags") or [])
    if "Base Game Only" in tags:
        return "Base Game Only"
    if "New Foundations" in tags and "Base Game" in tags:
        return "Base + NF"
    if "New Foundations" in tags:
        return "New Foundations"
    if "Base Game" in tags:
        return "Base Game"
    return str(card.get("product") or "Oath")


def infer_orientation(card: dict) -> str:
    ic = card.get("imageClass")
    if ic == "rotated":
        return "landscape"
    if ic == "square":
        return "square"
    return "portrait"


def render_csv(rows: list[dict], fieldnames: list[str]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row[k] for k in fieldnames})
    return buf.getvalue()


def main() -> None:
    payload = fetch_cards_json()
    all_cards = decode_compress_json(payload)
    oath_cards = [
        c
        for c in all_cards
        if c.get("game") == "oath"
        and c.get("locale") == "en-US"
        and c.get("product") != "oath-clockwork"
    ]

    master_rows = []
    for c in oath_cards:
        cid = c["id"]
        orientation = infer_orientation(c)
        master_rows.append(
            {
                "card_id": cid,
                "card_name": c["name"],
                "card_type": infer_card_type(c),
                "set_or_pool": infer_set_or_pool(c),
                "orientation": orientation,
                "orient": ORIENT_CODE[orientation],
                "card_url": f"https://cards.buriedgiant.com/card/{cid}",
                "image_url": encode_markdown_url(c["image"]),
            }
        )

    master_rows.sort(key=lambda r: (r["card_type"], r["card_name"].lower(), r["card_id"]))

    REFERENCES_DIR.mkdir(parents=True, exist_ok=True)
    SHARD_DIR.mkdir(parents=True, exist_ok=True)

    MASTER_CSV_PATH.write_text(render_csv(master_rows, MASTER_FIELDS), encoding="utf-8")

    nf_active = [r for r in master_rows if r["set_or_pool"] != "Base Game Only"]
    bg_only = sorted(
        [r for r in master_rows if r["set_or_pool"] == "Base Game Only"],
        key=lambda r: (r["card_type"], r["card_name"].lower(), r["card_id"]),
    )

    denizens = sorted(
        [r for r in nf_active if r["card_type"] == "Denizen"],
        key=lambda r: (r["card_name"].lower(), r["card_id"]),
    )

    shard_specs = [
        (
            "oath_visions_sites_banners.csv",
            "Visions, Oathkeepers, Banners, Sites (NF/Shared)",
            sorted(
                [
                    r
                    for r in nf_active
                    if r["card_type"]
                    in ("Vision", "Oathkeeper Goal", "Banner", "Site", "Reliquary")
                ],
                key=lambda r: (r["card_type"], r["card_name"].lower(), r["card_id"]),
            ),
        ),
        (
            "oath_relics.csv",
            "Relics (NF/Shared)",
            sorted(
                [r for r in nf_active if r["card_type"] == "Relic"],
                key=lambda r: (r["card_name"].lower(), r["card_id"]),
            ),
        ),
        (
            "oath_edifices.csv",
            "Edifices (NF/Shared)",
            sorted(
                [r for r in nf_active if r["card_type"] == "Edifice"],
                key=lambda r: (r["card_name"].lower(), r["card_id"]),
            ),
        ),
        (
            "oath_legacies_chronicle.csv",
            "Legacies, Chronicle, Setup (NF/Shared)",
            sorted(
                [
                    r
                    for r in nf_active
                    if r["card_type"] in ("Legacy", "Chronicle", "Setup")
                ],
                key=lambda r: (r["card_type"], r["card_name"].lower(), r["card_id"]),
            ),
        ),
        (
            "oath_denizens_a_d.csv",
            "Denizens A–D (NF/Shared)",
            [r for r in denizens if "A" <= r["card_name"][0].upper() <= "D"],
        ),
        (
            "oath_denizens_e_l.csv",
            "Denizens E–L (NF/Shared)",
            [r for r in denizens if "E" <= r["card_name"][0].upper() <= "L"],
        ),
        (
            "oath_denizens_m_r.csv",
            "Denizens M–R (NF/Shared)",
            [r for r in denizens if "M" <= r["card_name"][0].upper() <= "R"],
        ),
        (
            "oath_denizens_s_z.csv",
            "Denizens S–Z (NF/Shared)",
            [r for r in denizens if "S" <= r["card_name"][0].upper() <= "Z"],
        ),
        (
            "oath_base_game_only.csv",
            "Pre-NF Base Game Only (skip for NF matches)",
            bg_only,
        ),
    ]

    shard_meta = []
    shard_outputs: list[tuple[str, str]] = []
    total_sharded = 0
    for filename, description, shard_rows in shard_specs:
        csv_text = render_csv(shard_rows, SHARD_FIELDS)
        shard_path = SHARD_DIR / filename
        shard_path.write_text(csv_text, encoding="utf-8")
        shard_outputs.append((filename, csv_text))
        byte_size = len(csv_text.encode("utf-8"))
        assert byte_size < 9000, f"{filename} exceeded 9,000 bytes: {byte_size}"
        total_sharded += len(shard_rows)
        shard_meta.append((filename, description, len(shard_rows), byte_size))

    assert total_sharded == len(master_rows), (
        f"Sharded count {total_sharded} != master count {len(master_rows)}"
    )

    for row in master_rows:
        url = row["image_url"]
        for bad in ("(", ")", "'", " "):
            assert bad not in url, f"Unescaped {bad!r} in {row['card_id']}: {url}"

    lines = [
        "# Oath Card Art Index",
        "",
        "**Context Budget Rule:** **Single-Turn:** shortlist 8–14 cards and fetch at most 3–4 shards. **Two-Turn (Turn 2 HTML Export):** after Turn 1 locks the narrative, fetch all needed active shards (skip `oath_base_game_only.csv` for NF) to hydrate 2–4 gallery cards/round + hover-preview links on all mentioned cards.",
        "",
        f"Covers all **{len(master_rows)}** non-Clockwork English *Oath* cards (`5.0–8.0 KB` each). Columns: `card_id,card_name,orient,image_url` (`orient`: `P`=portrait, `L`=landscape->tag `[Landscape Site]`, `S`=square). Pre-encoded `%28`/`%29`/`%27`. Card link: `https://cards.buriedgiant.com/card/<card_id>`.",
        "",
        "| File | Coverage | Rows | Size | Raw URL |",
        "|---|---|---:|---:|---|",
    ]
    for filename, description, count, byte_size in shard_meta:
        raw_url = f"{RAW_BASE_URL}/{filename}"
        lines.append(
            f"| `{filename}` | {description} | {count} | {byte_size / 1024:.1f} KB | {raw_url} |"
        )
    lines.append("")

    index_md = "\n".join(lines)
    assert len(index_md.encode("utf-8")) < 2560, f"INDEX.md unexpectedly large: {len(index_md)}"
    INDEX_MD_PATH.write_text(index_md, encoding="utf-8")

    # Sync real shard files (no symlink, no 101 KB master CSV) into the skill bundle
    if SKILL_REFERENCES_DIR.is_symlink():
        SKILL_REFERENCES_DIR.unlink()
    SKILL_OATH_SHARD_DIR.mkdir(parents=True, exist_ok=True)
    expected_csvs = {filename for filename, _ in shard_outputs}
    for existing_csv in SKILL_OATH_SHARD_DIR.glob("*.csv"):
        if existing_csv.name not in expected_csvs:
            existing_csv.unlink()
    for filename, csv_text in shard_outputs:
        (SKILL_OATH_SHARD_DIR / filename).write_text(csv_text, encoding="utf-8")
    (SKILL_OATH_SHARD_DIR / "INDEX.md").write_text(index_md, encoding="utf-8")

    print(f"Wrote master index: {MASTER_CSV_PATH} ({len(master_rows)} rows)")
    for filename, description, count, byte_size in shard_meta:
        print(f"  {filename:32s} {count:3d} rows  {byte_size:5d} B  ({description})")
    print(f"Wrote manifest: {INDEX_MD_PATH} ({len(index_md.encode('utf-8'))} B)")
    print(f"Synced {len(shard_outputs) + 1} files to {SKILL_OATH_SHARD_DIR}")


if __name__ == "__main__":
    main()
