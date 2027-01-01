"""Static, read-only view of one published village. No GitHub credentials at runtime."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
from shutil import copyfile
import subprocess

from . import __version__, foundation, proposals
from .town import ROME, Town, save

PUBLIC = foundation.LIVE_REPO
ASSETS = ("index.html", "style.css", "app.js", "valley.js", "icon.svg")
STATS = ("food", "wood", "coins", "joy", "population")


def history(root):
    """Read recent *changes*, including the evenings that preceded the web release."""
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True)
    records = git("log", "-40", "--first-parent", "--format=%H %cI", "--",
                  "town/session.json", "town/days/0000.json").strip().splitlines()
    for line in reversed(records):
        rev, timestamp = line.split()
        session = json.loads(git("show", rev + ":town/session.json"))
        if session["repo"] != PUBLIC:
            continue
        day = json.loads(git("show", f"{rev}:town/days/{session['turn']:04}.json"))
        yield rev, timestamp, session, day


def chronicle(records):
    """Use logical dates for delayed evening arrivals and Rome dates for sign-ups."""
    events = []
    previous = None
    for rev, stamp, session, day in records:
        phase = session.get("foundation", {})
        state = day["state"]
        date = datetime.fromisoformat(stamp.replace("Z", "+00:00")).astimezone(ROME).date().isoformat()
        def add(kind, value, when=date):
            events.append({"kind": kind, "value": value, "date": when, "revision": rev})
        if previous:
            before, old = previous
            prior = before.get("foundation", {})
            count = phase.get("players", 0)
            if count != prior.get("players", 0):
                add("players", count)
            for role in state.get("roles", ()):
                if role not in old.get("roles", ()):
                    add("role", role, phase.get("last_evening") or date)
            tree = state.get("new_year_tree", {})
            if tree and not old.get("new_year_tree"):
                add("tree", "seed", tree["planted_on"])
            if tree.get("stage") and tree.get("stage") != old.get("new_year_tree", {}).get("stage"):
                if tree["stage"] not in ("seed", "blossom"):
                    add("tree", tree["stage"], phase.get("last_evening") or date)
            if session.get("first_bloom") and not before.get("first_bloom"):
                add("tree", "blossom", session["first_bloom"])
            if session.get("poll") and not before.get("poll") and not state["turn"]:
                add("vote", 1)
        if state["turn"] and (not previous or state["turn"] != previous[1]["turn"]):
            add("turn", {"turn": state["turn"], "title": day["story"]["title"]})
        previous = session, state
    return sorted(reversed(events), key=lambda x: x["date"], reverse=True)[:20]


def snapshot(town, records):
    repo = town.meta["repo"]
    if repo != PUBLIC:
        raise ValueError("The public map can only be built from ForkTown-Live")
    rev, updated, meta, day = records[-1]
    if day != town.current or meta != town.meta:
        raise ValueError("Uncommitted save or mismatched history")
    def issue(number):
        if type(number) is not int or number < 1:
            raise ValueError("Invalid issue number")
        return number
    phase = meta.get("foundation", {})
    state = proposals.scene(town)
    stats = {key: state[key] for key in STATS}
    result = dict(version=__version__, repo=repo, revision=rev, updated=updated,
                  name=state["name"], season=state["season"], turn=state["turn"],
                  stats=stats, roles=state.get("roles", []), players=phase.get("players", 0),
                  lastEvening=phase.get("last_evening"), founding=town.founding, paused=town.paused,
                  jobOrder=list(foundation.JOBS),
                  jobs={k: {"it": list(v[:2]), "en": list(v[2:])} for k, v in foundation.JOBS.items()},
                  minimum=foundation.MIN_PLAYERS, events=chronicle(records), tree=None,
                  registration=None, poll=None, story=day.get("story"))
    if town.founding:
        if meta["poll"] or not phase.get("register"):
            raise ValueError("Missing or inconsistent registration")
        result["registration"] = issue(phase["register"]["number"])
    elif meta.get("poll"):
        poll = meta["poll"]
        result["poll"] = dict(number=issue(poll["number"]), due=poll["due"], offer=day["offer"])
    if tree := state.get("new_year_tree"):
        match = re.fullmatch(r"https://github\.com/" + re.escape(repo) + r"/issues/([1-9][0-9]*)", tree["proposal"])
        if not match:
            raise ValueError("Unexpected tree proposal")
        it, en = proposals.STAGES[tree["stage"]]
        result["tree"] = {"number": int(match[1]), "stage": tree["stage"], "it": it, "en": en}
    return result


def build(root, dest):
    town = Town(root)
    if town.meta["repo"] != PUBLIC:
        raise ValueError("Use the public checkout as the source")
    payload = snapshot(town, list(history(root)))
    dest.mkdir(parents=True, exist_ok=True)
    if any(dest.iterdir()):
        raise ValueError("Choose an empty output directory")
    for name in ASSETS:
        copyfile(Path(__file__).resolve().parents[1] / "web" / name, dest / name)
    copyfile(town.folder / "valley.png", dest / "valley.png")
    save(dest / "village.json", payload)
    print(f"ForkTown {__version__} · {payload['revision'][:7]} · {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--source", type=Path, default=Path.cwd())
    args = parser.parse_args()
    build(args.source, args.destination)
