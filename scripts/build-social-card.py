#!/usr/bin/env python3
"""Generate the repository's social card from the current department tree."""
import json
from pathlib import Path
import sys

from site_config import NAME, REPO, THEME_CSS, THEME_SCRIPT, find_chromium, screenshot

ROOT = Path(__file__).resolve().parent.parent
HTML_OUT = ROOT / "docs" / "assets" / "social-card.html"
PNG_OUT = ROOT / "docs" / "assets" / "social-preview.png"
WIDTH, HEIGHT = 1280, 640


def render_html():
    depts = len(list((ROOT / "plugins").glob("*/.claude-plugin/plugin.json")))
    skills = len(list((ROOT / "plugins").glob("*/skills/*/SKILL.md")))
    sources = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{NAME}</title>
{THEME_SCRIPT}
<style>
{THEME_CSS}
* {{ box-sizing:border-box; }}
html,body {{ width:{WIDTH}px; height:{HEIGHT}px; margin:0; overflow:hidden; }}
body {{ background:var(--cp-bg); color:var(--cp-text);
font-family:"Segoe UI",Aptos,Calibri,-apple-system,BlinkMacSystemFont,sans-serif;
padding:72px 80px; border-left:12px solid var(--cp-accent); }}
.eyebrow {{ color:var(--cp-text-muted); text-transform:uppercase; letter-spacing:.12em;
font:20px Consolas,"Courier New",Courier,monospace; }}
h1 {{ font-size:100px; letter-spacing:-.05em; margin:32px 0 12px; }}
.tagline {{ font-size:36px; color:var(--cp-text-muted); margin:0 0 32px; }}
.command {{ display:inline-block; background:var(--cp-surface); border:1px solid var(--cp-border);
border-radius:16px; padding:20px 24px; font:24px Consolas,"Courier New",Courier,monospace; }}
.command b {{ color:var(--cp-accent); }}
.meta {{ margin-top:48px; padding-top:20px; border-top:1px solid var(--cp-border);
font-size:22px; color:var(--cp-text-muted); }}
.meta b {{ color:var(--cp-text); }}
</style></head><body>
<div class="eyebrow">{REPO}</div>
<h1>{NAME}</h1><p class="tagline">Add a department, not a prompt.</p>
<div class="command">/plugin install security<b>@{sources['name']}</b></div>
<div class="meta"><b>{depts}</b> departments · <b>{skills}</b> skills ·
Claude Code, ChatGPT &amp; Codex · MIT</div>
</body></html>
"""


def main():
    content = render_html()
    if "--check" in sys.argv:
        current = HTML_OUT.read_text(encoding="utf-8") if HTML_OUT.exists() else ""
        if current != content:
            print("social card is stale")
            return 1
        print("social card is current")
        return 0
    HTML_OUT.write_text(content, encoding="utf-8")
    if "--html" not in sys.argv:
        browser = find_chromium()
        if not browser:
            print("No Chromium browser found; set HEADCOUNT_BROWSER to render the social preview.")
            return 1
        kb = screenshot(browser, HTML_OUT, PNG_OUT, WIDTH, HEIGHT, "dark")
        print(f"social preview rendered: {kb} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
