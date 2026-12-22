"""World Soccer Talk headlines and TV schedule through the ScrapingBee HTML API.

    export SCRAPINGBEE_API_KEY=your_key
    python wst_client.py news --match "manchester united"
    python wst_client.py schedule premier-league --out fixtures.csv
"""
import argparse
import csv
import json
import os
import sys
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass

import requests
from bs4 import BeautifulSoup

API = "https://app.scrapingbee.com/api/v1/"
SITE = "https://worldsoccertalk.com"
LEAGUES = ("premier-league", "la-liga", "bundesliga", "serie-a", "mls", "liga-mx")


@dataclass
class Story:
    title: str
    category: str
    published: str
    link: str


@dataclass
class Fixture:
    date: str
    kick_off: str  # US Eastern time, as printed on the page
    home: str
    away: str
    competition: str
    channels: str


def fetch(url: str, must_contain: str, retries: int = 3) -> str:
    """Return the page body. A 200 without the marker counts as a failure."""
    key = os.environ["SCRAPINGBEE_API_KEY"]
    for attempt in range(1, retries + 1):
        r = requests.get(
            API,
            headers={"Authorization": f"Bearer {key}"},
            params={"url": url, "render_js": "false"},
            timeout=90,
        )
        if r.status_code == 200 and must_contain in r.text:
            r.encoding = "utf-8"
            print(f"[{r.headers.get('spb-cost')} credit] {url}", file=sys.stderr)
            return r.text
        if r.status_code != 500:  # only ScrapingBee's unbilled 500 is retried
            break
        time.sleep(2 * attempt)
    raise RuntimeError(f"{url}: status {r.status_code}, marker {must_contain!r} missing")


def text(node) -> str:
    return " ".join(node.get_text(" ").split()) if node else ""


def news() -> list[Story]:
    """Headlines from the RSS feed. Article bodies are deliberately left behind."""
    root = ET.fromstring(fetch(f"{SITE}/rss/feed", "<item>").strip())
    return [
        Story(
            title=item.findtext("title", "").strip(),
            category=item.findtext("category", "").strip(),
            published=item.findtext("pubDate", "").strip(),
            link=item.findtext("link", "").strip(),
        )
        for item in root.iter("item")
    ]


def schedule(league: str) -> list[Fixture]:
    soup = BeautifulSoup(
        fetch(f"{SITE}/{league}-tv-schedule/", "text-stvsMatchHour"), "html.parser")
    fixtures = []
    for heading in soup.select("h3.text-stvsDateColor"):
        for row in heading.parent.select("ul > li"):
            title = text(row.select_one("h4"))
            if " vs. " not in title:
                continue
            teams, _, competition = title.partition(" (")
            home, away = teams.split(" vs. ", 1)
            # each channel is printed twice, once for phones and once for desktops
            channels = [text(box.a) for box in row.select(".text-stvsProviderLink")]
            fixtures.append(Fixture(
                date=text(heading),
                kick_off=text(row.select_one(".text-stvsMatchHour")),
                home=home,
                away=away,
                competition=competition.strip(" )"),
                channels=", ".join(channels),
            ))
    return fixtures


def save(rows: list[dict], path: str) -> None:
    if path.endswith(".csv"):
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    else:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=2, ensure_ascii=False)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("news")
    n.add_argument("--match", default="", help="only titles containing this text")
    s = sub.add_parser("schedule")
    s.add_argument("league", choices=LEAGUES)
    for command in (n, s):
        command.add_argument("--out", help="file ending .csv or .json")
    a = p.parse_args()

    if a.cmd == "news":
        rows = [asdict(x) for x in news() if a.match.lower() in x.title.lower()]
    else:
        rows = [asdict(x) for x in schedule(a.league)]
    if a.out and rows:
        save(rows, a.out)
        print(f"{len(rows)} rows written to {a.out}")
    else:
        print(json.dumps(rows, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
