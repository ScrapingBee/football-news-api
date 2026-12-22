"""Follow one club: its next televised matches and any new headlines.

    python wst_club_watch.py "Manchester United" --league premier-league
"""
import argparse
import json
import pathlib
from dataclasses import asdict

from wst_client import LEAGUES, news, schedule


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("club")
    p.add_argument("--league", choices=LEAGUES, default="premier-league")
    a = p.parse_args()
    club = a.club.lower()
    state = pathlib.Path(f"seen_{club.replace(' ', '_')}.json")
    seen = set(json.loads(state.read_text())) if state.exists() else set()

    matches = [asdict(f) for f in schedule(a.league) if club in (f.home.lower(), f.away.lower())]
    fresh = [asdict(s) for s in news() if club in s.title.lower() and s.link not in seen]
    print(json.dumps({"matches": matches, "new_stories": fresh}, indent=2, ensure_ascii=False))
    state.write_text(json.dumps(sorted(seen | {s["link"] for s in fresh})))


if __name__ == "__main__":
    main()
