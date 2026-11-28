"""Shared repository identity, offline theme, and screenshot support."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

REPO = "eriic-builds/headcount-lam"
NAME = "headcount-lam"
MAINTAINER = "eriic-builds"
MARKETPLACE = "headcount"
REPO_URL = f"https://github.com/{REPO}"
BLOB = f"{REPO_URL}/blob/main"

THEME_SCRIPT = """<script>
  (() => {
    const param = new URLSearchParams(window.location.search).get("scoutTheme");
    const theme =
      param || (window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    document.documentElement.setAttribute("data-theme", theme);
  })();
</script>"""

THEME_CSS = """:root {
  color-scheme: light;
  --cp-bg: #f7f4ef;
  --cp-bg-elevated: #fcfbf8;
  --cp-surface: #ffffff;
  --cp-surface-soft: #f5f5f5;
  --cp-border: #dedede;
  --cp-border-strong: #919191;
  --cp-text: #242424;
  --cp-text-muted: #5c5c5c;
  --cp-text-soft: #6f6f6f;
  --cp-accent: #b11f4b;
  --cp-accent-hover: #9a1a41;
  --cp-accent-soft: rgba(177, 31, 75, 0.08);
  --cp-accent-fg: #ffffff;
  --cp-success: #16a34a;
  --cp-danger: #dc2626;
  --cp-warning: #f59e0b;
  --cp-link: #0078d4;
  --cp-shadow: 0 18px 48px rgba(0, 0, 0, 0.12);
  --cp-overlay: rgba(255, 255, 255, 0.8);
  --cp-panel: rgba(255, 255, 255, 0.86);
  --cp-panel-strong: rgba(255, 255, 255, 0.96);
  --cp-sheen: rgba(255, 255, 255, 0.55);
  --cp-highlight: rgba(177, 31, 75, 0.12);
}
html[data-theme="dark"] {
  color-scheme: dark;
  --cp-bg: #3d3b3a;
  --cp-bg-elevated: #343231;
  --cp-surface: #292929;
  --cp-surface-soft: #2e2e2e;
  --cp-border: #474747;
  --cp-border-strong: #5f5f5f;
  --cp-text: #dedede;
  --cp-text-muted: #919191;
  --cp-text-soft: #b0b0b0;
  --cp-accent: #fd8ea1;
  --cp-accent-hover: #fb7b91;
  --cp-accent-soft: rgba(253, 142, 161, 0.14);
  --cp-accent-fg: #1a1a1a;
  --cp-success: #4ade80;
  --cp-danger: #f87171;
  --cp-warning: #fbbf24;
  --cp-link: #4da6ff;
  --cp-shadow: 0 18px 48px rgba(0, 0, 0, 0.32);
  --cp-overlay: rgba(41, 41, 41, 0.88);
  --cp-panel: rgba(41, 41, 41, 0.72);
  --cp-panel-strong: rgba(41, 41, 41, 0.96);
  --cp-sheen: rgba(255, 255, 255, 0.04);
  --cp-highlight: rgba(253, 142, 161, 0.12);
}"""


def find_chromium():
    candidates = [
        os.environ.get("HEADCOUNT_BROWSER"),
        *(shutil.which(name) for name in
          ("chromium", "chromium-browser", "google-chrome", "msedge")),
        str(Path(os.environ.get("PROGRAMFILES(X86)", "")) /
            "Microsoft" / "Edge" / "Application" / "msedge.exe"),
        str(Path(os.environ.get("PROGRAMFILES", "")) /
            "Google" / "Chrome" / "Application" / "chrome.exe"),
    ]
    return next((path for path in candidates if path and Path(path).is_file()), None)


def screenshot(browser, source, output, width, height, theme="light"):
    with tempfile.TemporaryDirectory(prefix="headcount-screenshot-") as profile:
        subprocess.run([
            browser, "--headless", "--disable-gpu", "--hide-scrollbars",
            "--no-first-run", "--no-default-browser-check",
            f"--user-data-dir={profile}", "--force-device-scale-factor=2",
            f"--window-size={width},{height}", "--virtual-time-budget=3000",
            f"--screenshot={Path(output).resolve()}",
            f"{Path(source).resolve().as_uri()}?scoutTheme={theme}",
        ], check=True, capture_output=True, timeout=60)
    return Path(output).stat().st_size // 1024
