#!/usr/bin/env python3
"""
Keeps <lastmod> in sitemap.xml truthful, so Google knows which pages are new or
changed. Pages edited since the last commit get today's date; a page whose only
change is its "Read next" block keeps its old date. Runs after every publish.
"""
import datetime
import re
import subprocess
from pathlib import Path

from links import BLOCK

ROOT = Path(__file__).resolve().parent.parent
SITEMAP = ROOT / "sitemap.xml"
SITE = "https://realvalueportfolio.com/"
URL = re.compile(r"<url>.*?</url>", re.S)


def file_for(loc):
    path = loc.replace(SITE, "", 1)
    return path + "index.html" if path == "" or path.endswith("/") else path


def really_changed(path):
    old = subprocess.run(["git", "show", f"HEAD:{path}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if old.returncode:
        return True  # new page
    strip = lambda t: re.sub(r"\s+", " ", BLOCK.sub("", t))
    return strip(old.stdout) != strip((ROOT / path).read_text(encoding="utf-8"))


def set_dates(dates):
    """dates: file path -> YYYY-MM-DD. Pages not listed keep what they have."""
    def fix(m):
        entry = m.group(0)
        day = dates.get(file_for(re.search(r"<loc>(.*?)</loc>", entry).group(1)))
        if not day:
            return entry
        entry = re.sub(r"\s*<lastmod>.*?</lastmod>", "", entry)
        return entry.replace("</loc>", f"</loc>\n    <lastmod>{day}</lastmod>", 1)
    text = SITEMAP.read_text(encoding="utf-8")
    new = URL.sub(fix, text)
    if new != text:
        SITEMAP.write_text(new, encoding="utf-8")


def stamp():
    out = subprocess.run(["git", "status", "--porcelain", "-uall", "--", "*.html"], cwd=ROOT,
                         capture_output=True, text=True).stdout
    changed = [line[3:].strip('"') for line in out.splitlines() if line[0] != "D" and line[1] != "D"]
    today = datetime.date.today().isoformat()
    set_dates({p: today for p in changed if really_changed(p)})


if __name__ == "__main__":
    stamp()
