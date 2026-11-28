#!/usr/bin/env python3
"""Apply and verify the private repository's canonical Claude marketplace identity."""
import argparse
import json
from pathlib import Path

from site_config import MAINTAINER, MARKETPLACE, REPO_URL

ROOT = Path(__file__).resolve().parent.parent


def targets():
    path = ROOT / ".claude-plugin" / "marketplace.json"
    marketplace = json.loads(path.read_text(encoding="utf-8"))
    marketplace["name"] = MARKETPLACE
    marketplace["owner"] = {"name": MAINTAINER}
    for plugin in marketplace["plugins"]:
        plugin["author"] = {"name": "Headcount contributors"}
    wanted = {path: marketplace}
    for path in sorted((ROOT / "plugins").glob("*/.claude-plugin/plugin.json")):
        plugin = json.loads(path.read_text(encoding="utf-8"))
        plugin["author"] = {"name": "Headcount contributors"}
        plugin["repository"] = REPO_URL
        wanted[path] = plugin
    return wanted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    problems = 0
    for path, value in targets().items():
        if args.check:
            if json.loads(path.read_text(encoding="utf-8")) != value:
                print(f"repository identity is stale: {path.relative_to(ROOT)}")
                problems += 1
        else:
            path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    print(f"repository identity: {problems} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
