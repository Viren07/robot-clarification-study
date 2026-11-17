"""Sort data/paired/*.json into data/paired/<lineage>/ and rewrite every path that
references them, so the run scripts and helper scripts keep working.

Lineages mirror results/: final330 is the current headline dataset, final102 is the
8-run study line, templates is the screened template development line, dev holds the
early group and pilot sets that nothing current depends on.

Usage:  python src/organize_data.py [--dry-run]
"""
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAIRED = ROOT / "data" / "paired"

LINEAGE = {
    "final_330.json": "final330", "test330_294.json": "final330", "calib330_36.json": "final330",
    "final_252.json": "final252",
    "final_102.json": "final102", "final_calib27.json": "final102",
    "tmpl_a.json": "templates", "tmpl_b.json": "templates", "tmpl_c.json": "templates",
    "tmpl_all.json": "templates", "pilot_v2.json": "templates", "pilot_v3.json": "templates",
    "optionB_54.json": "optionB", "optionB_calib27.json": "optionB",
    "group1_18.json": "dev", "group2_18.json": "dev", "group3_34.json": "dev",
    "paired_pilot68.json": "dev", "rewrite3_check.json": "dev",
}
# Files that may name these datasets by path. Scanned, not guessed.
SCAN = ["*.sh", "src/*.py", "docs/*.md", "README.md"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    moves = []
    for name, lin in LINEAGE.items():
        src = PAIRED / name
        if src.exists():
            moves.append((src, PAIRED / lin / name))
    unlisted = [p.name for p in PAIRED.glob("*.json") if p.name not in LINEAGE]
    if unlisted:
        print("NOT in LINEAGE, left alone (add them before relying on this):")
        for u in unlisted:
            print("  " + u)

    # Rewrite references first, so a half-done move never leaves broken paths behind.
    edits = 0
    for pat in SCAN:
        for f in sorted(ROOT.glob(pat)):
            t = o = f.read_text(encoding="utf-8")
            for name, lin in LINEAGE.items():
                t = t.replace(f"data/paired/{name}", f"data/paired/{lin}/{name}")
            if t != o:
                n = sum(1 for name, lin in LINEAGE.items()
                        if f"data/paired/{lin}/{name}" in t and f"data/paired/{name}" in o)
                print(f"  rewrite {f.relative_to(ROOT)} ({n} path(s))")
                edits += 1
                if not args.dry_run:
                    f.write_text(t, encoding="utf-8", newline="\n")

    for src, dst in moves:
        print(f"{src.relative_to(PAIRED)}  ->  {dst.relative_to(PAIRED)}")
        if not args.dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
    print(f"\n{len(moves)} file(s) {'would move' if args.dry_run else 'moved'}, "
          f"{edits} file(s) {'would be' if args.dry_run else ''} rewritten")


if __name__ == "__main__":
    main()
