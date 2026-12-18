"""Acquire site detail pages, without downloading individual revision bodies."""

import json
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from analysis.fetch import ROOT, SOURCES, fetch


def main() -> None:
    soup = BeautifulSoup((ROOT / "raw/explorer_sites.html").read_text(encoding="utf-8"), "html.parser")
    manifest = json.loads((ROOT / "raw/manifest.json").read_text(encoding="utf-8"))
    saved = {row["name"] for row in manifest}
    for tag in soup.select('[data-testid="site-row"]'):
        site_id = str(tag["href"])
        name = "site_" + site_id.replace(".", "_")
        # Successful and failed fetches are frozen. Do not silently retry again.
        if name not in saved:
            fetch(name, urljoin(SOURCES["explorer_sites"], site_id))


if __name__ == "__main__":
    main()
