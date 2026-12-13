#!/usr/bin/env python3
"""Build standalone English and Russian skill downloads from a fixed file list."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "video-close-reading"
FILES = (
    "SKILL.md", "agents/openai.yaml", "assets/example.json", "assets/reader.html",
    "references/evidence.md", "references/production.md", "scripts/measure.py",
    "scripts/study.py", "scripts/reel.py",
)


def localize(page, directory):
    labels = json.loads((directory / "assets/player.json").read_text(encoding="utf-8"))
    for source, target in labels.items():
        seen = False
        for left, right in [(">", "<"), ('"', '"'), ("'", "'")]:
            token = left + source + right
            if token in page:
                if re.search(r"""[<>"'\\]""", target):
                    raise ValueError(f"Unsafe character in {source!r}")
                page = page.replace(token, left + target + right)
                seen = True
        if not seen:
            raise ValueError(f"Missing template text {source!r}")
    return (page.replace('<html lang="en">', '<html lang="ru">')
            .replace("fromCharCode(65+n)", "fromCharCode(1040+n)")
            .replace("+'.'+String(k%100)", "+','+String(k%100)"))


def content(path, lang):
    directory = ROOT/"locales"/lang
    src = ROOT/path
    if lang != "en":
        alternate = directory/("guide.md" if path == "SKILL.md" else path)
        if alternate.is_file():
            src = alternate
        if path == "assets/reader.html":
            return localize(src.read_text(encoding="utf-8"), directory).encode("utf-8")
    return src.read_bytes()


def build(out, lang):
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{NAME}-{lang}.zip"
    with ZipFile(path, "w") as archive:
        for name in FILES:
            entry = ZipInfo(f"{NAME}/{name}", date_time=(2020, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content(name, lang), compress_type=ZIP_DEFLATED, compresslevel=9)
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"downloads")
    args = parser.parse_args()
    for language in ("en", "ru"):
        print(build(args.out, language))
