#!/usr/bin/env python3
"""Install independent sales skills; dry run by default. Standard library only."""
import argparse
import json
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills" / "sales"
NAMES = sorted(p.name for p in SOURCE.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=Path.home() / ".hermes")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--no-backup", action="store_true")
    parser.add_argument("--skip-validate", action="store_true", help="legacy compatibility; no schema validation required")
    parser.add_argument("--skill", action="append", choices=NAMES, help="install only this skill; repeat to select several")
    args = parser.parse_args()
    target = args.target.expanduser().resolve()
    if target == Path("/") or target == ROOT or ROOT in target.parents:
        parser.error("unsafe target")
    dest = target / "skills" / "sales"
    if dest.resolve() != dest:
        parser.error("symlinked skill directory is not supported")
    names = sorted(set(args.skill or NAMES))
    manifest_path = target / "INSTALL-MANIFEST.json"
    previous = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    managed = previous.get("skills", {})
    if not isinstance(managed, dict):
        parser.error("invalid existing manifest")
    actions = {}
    for name in names:
        final = dest / name
        if final.is_symlink():
            parser.error("refusing symlink: " + str(final))
        if final.exists() and not final.is_dir():
            parser.error("not a skill directory: " + str(final))
        actions[name] = "replace" if final.exists() and args.force else "skip" if final.exists() else "create"
        print(f"{actions[name]:8} {final}")
    if not args.apply:
        print("Dry run; nothing written.")
        return 0
    dest.mkdir(parents=True, exist_ok=True)
    backup = None
    if not args.no_backup and any(a == "replace" for a in actions.values()):
        backup = Path(tempfile.mkdtemp(prefix=".backup-", dir=dest))
        for name, action in actions.items():
            if action == "replace":
                shutil.copytree(dest / name, backup / name)
        print(f"Backup: {backup}")
    with tempfile.TemporaryDirectory(prefix=".staging-", dir=dest) as tmp:
        stage = Path(tmp)
        for name, action in actions.items():
            if action != "skip":
                (stage / name).mkdir()
                shutil.copy2(SOURCE / name / "SKILL.md", stage / name / "SKILL.md")
        for name, action in actions.items():
            if action == "skip":
                continue
            final = dest / name
            old = stage / (name + ".old")
            if final.exists():
                final.rename(old)
            try:
                (stage / name).rename(final)
            except OSError:
                if old.exists():
                    old.rename(final)
                raise
            managed[name] = {"version": "2.0.0"}
    manifest_path.write_text(json.dumps({"skills": managed}, indent=2) + "\n", encoding="utf-8")
    print("Installed selected skills. Configure business sources and tools in the agent profile.")
    print("Existing passports, plugins, CRM and profile instructions were not changed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
