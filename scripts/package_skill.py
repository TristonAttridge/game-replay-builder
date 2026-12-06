#!/usr/bin/env python3
"""Validate and package skills/game-replay-analyzer into dist/game-replay-analyzer.zip."""

from __future__ import annotations

import os
import re
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "game-replay-analyzer"
REPO_OATH_DIR = REPO_ROOT / "references" / "oath"
DIST_ZIP = REPO_ROOT / "dist" / "game-replay-analyzer.zip"

MAX_NAME_LEN = 64
MAX_DESC_LEN = 1024
MAX_BODY_LEN = 500_000
MAX_FILES = 100
MAX_BYTES = 100 * 1024 * 1024
MAX_DEPTH = 10
ALLOWED_EXTS = {".md", ".csv", ".txt", ".json"}

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def parse_frontmatter(skill_md: Path) -> tuple[str, str, str]:
    text = skill_md.read_text(encoding="utf-8")
    assert len(text) <= MAX_BODY_LEN, f"SKILL.md exceeded {MAX_BODY_LEN} chars: {len(text)}"
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter '---'")
    end_idx = text.find("\n---\n", 4)
    if end_idx == -1:
        raise ValueError("SKILL.md is missing closing YAML frontmatter '---'")

    fm_block = text[4:end_idx]
    body = text[end_idx + 5 :].strip()
    assert body, "SKILL.md instructions body after frontmatter must not be empty"

    fields: dict[str, str] = {}
    for line in fm_block.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" not in stripped:
            raise ValueError(f"Unsupported frontmatter line: {line!r}")
        k, v = stripped.split(":", 1)
        k = k.strip()
        v = v.strip()
        if len(v) >= 2 and ((v[0] == '"' and v[-1] == '"') or (v[0] == "'" and v[-1] == "'")):
            v = v[1:-1]
        fields[k] = v

    name = fields.get("name", "")
    desc = fields.get("description", "")
    assert name, "SKILL.md frontmatter missing 'name'"
    assert KEBAB_RE.match(name), f"Skill name must be kebab-case: {name!r}"
    assert len(name) <= MAX_NAME_LEN, f"Skill name exceeded {MAX_NAME_LEN} chars: {len(name)}"
    assert name == SKILL_DIR.name, f"Skill name {name!r} != directory name {SKILL_DIR.name!r}"
    assert desc, "SKILL.md frontmatter missing 'description'"
    assert len(desc) <= MAX_DESC_LEN, (
        f"Skill description exceeded {MAX_DESC_LEN} chars: {len(desc)}"
    )
    return name, desc, body


def collect_skill_files() -> list[tuple[Path, str]]:
    assert SKILL_DIR.exists() and SKILL_DIR.is_dir(), f"Missing skill dir: {SKILL_DIR}"
    assert not SKILL_DIR.is_symlink(), f"Skill dir must not be a symlink: {SKILL_DIR}"
    refs_dir = SKILL_DIR / "references"
    assert not refs_dir.is_symlink(), (
        f"{refs_dir} must be a real directory, not a symlink (run scripts/build_oath_index.py)"
    )

    collected: list[tuple[Path, str]] = []
    seen_rel: set[str] = set()

    for root, dirs, files in os.walk(SKILL_DIR, followlinks=False):
        root_path = Path(root)
        for d in dirs:
            d_path = root_path / d
            assert not d_path.is_symlink(), f"Symlink directory not allowed: {d_path}"
            assert not d.startswith("."), f"Hidden directory not allowed: {d_path}"
            assert d != "__pycache__", f"Cache directory not allowed: {d_path}"

        for f in files:
            f_path = root_path / f
            assert not f_path.is_symlink(), f"Symlink file not allowed: {f_path}"
            assert not f.startswith("."), f"Hidden file not allowed: {f_path}"
            assert f_path.suffix.lower() in ALLOWED_EXTS, (
                f"Unsupported extension in skill bundle: {f_path}"
            )
            rel = f_path.relative_to(SKILL_DIR)
            assert ".." not in rel.parts, f"Invalid parent segment in path: {rel}"
            assert len(rel.parts) - 1 <= MAX_DEPTH, f"Path exceeds max depth {MAX_DEPTH}: {rel}"
            rel_posix = rel.as_posix()
            assert rel_posix not in seen_rel, f"Duplicate relative path: {rel_posix}"
            seen_rel.add(rel_posix)
            collected.append((f_path, rel_posix))

    collected.sort(key=lambda item: item[1])
    assert len(collected) <= MAX_FILES, f"Too many files ({len(collected)} > {MAX_FILES})"

    total_bytes = sum(p.stat().st_size for p, _ in collected)
    assert total_bytes <= MAX_BYTES, f"Uncompressed size exceeds {MAX_BYTES} B: {total_bytes}"

    # Verify Oath shard sync integrity and ensure the 101 KB master CSV is not bundled
    assert not (refs_dir / "oath_card_index.csv").exists(), (
        "Master oath_card_index.csv must not be bundled inside skills/game-replay-analyzer/references/"
    )
    skill_oath_dir = refs_dir / "oath"
    assert skill_oath_dir.is_dir(), f"Missing bundled Oath directory: {skill_oath_dir}"
    expected_repo_files = {
        p.name: p.read_bytes()
        for p in REPO_OATH_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".md", ".csv"}
    }
    bundled_oath_files = {p.name: p.read_bytes() for p in skill_oath_dir.iterdir() if p.is_file()}
    assert set(bundled_oath_files.keys()) == set(expected_repo_files.keys()), (
        f"Bundled Oath files out of sync with {REPO_OATH_DIR}: "
        f"extra={set(bundled_oath_files) - set(expected_repo_files)}, "
        f"missing={set(expected_repo_files) - set(bundled_oath_files)}"
    )
    for fname, repo_bytes in expected_repo_files.items():
        assert bundled_oath_files[fname] == repo_bytes, (
            f"Bundled {fname} differs from {REPO_OATH_DIR / fname}; run scripts/build_oath_index.py"
        )

    return collected


def build_zip(files: list[tuple[Path, str]]) -> tuple[int, int]:
    DIST_ZIP.parent.mkdir(parents=True, exist_ok=True)
    uncompressed_total = 0
    with zipfile.ZipFile(DIST_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for f_path, rel_posix in files:
            data = f_path.read_bytes()
            uncompressed_total += len(data)
            arcname = f"{SKILL_DIR.name}/{rel_posix}"
            zi = zipfile.ZipInfo(arcname, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, data)

    compressed_size = DIST_ZIP.stat().st_size
    assert compressed_size <= MAX_BYTES, (
        f"Compressed ZIP exceeds {MAX_BYTES} B: {compressed_size}"
    )

    with zipfile.ZipFile(DIST_ZIP, "r") as zf:
        bad_member = zf.testzip()
        assert bad_member is None, f"Corrupted ZIP member: {bad_member}"
        names = zf.namelist()
        assert len(names) == len(set(names)), "Duplicate entries inside ZIP archive"
        assert all(".." not in Path(n).parts for n in names), "Parent reference found in ZIP"
        assert f"{SKILL_DIR.name}/SKILL.md" in names, "Missing root SKILL.md inside wrapper folder"
        assert sum(1 for n in names if Path(n).name == "SKILL.md") == 1, (
            "ZIP must contain exactly one SKILL.md"
        )

    return uncompressed_total, compressed_size


def main() -> None:
    skill_md = SKILL_DIR / "SKILL.md"
    name, desc, _ = parse_frontmatter(skill_md)
    files = collect_skill_files()
    uncompressed_total, compressed_size = build_zip(files)

    print(
        f"Packaged skill '{name}' (desc={len(desc)} chars) -> {DIST_ZIP} "
        f"({len(files)} files, {uncompressed_total:,} B raw, {compressed_size:,} B zip)"
    )
    for _, rel_posix in files:
        print(f"  {SKILL_DIR.name}/{rel_posix}")


if __name__ == "__main__":
    main()
