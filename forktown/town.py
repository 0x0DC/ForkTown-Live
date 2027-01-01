"""Town saves and secret-free, reproducible vote records."""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from shutil import copy2
from zoneinfo import ZoneInfo

from . import engine, foundation, proposals

REACTIONS = ("+1", "heart", "rocket")
ROME = ZoneInfo("Europe/Rome")
MIN_VOTING_TIME = timedelta(hours=18)


def next_deadline(now):
    today = now.astimezone(ROME).date()
    deadline = datetime.combine(today, time(21), ROME)
    # Compare elapsed time in UTC, including Rome's two daylight-saving transitions.
    if deadline.astimezone(timezone.utc) - now.astimezone(timezone.utc) < MIN_VOTING_TIME:
        deadline += timedelta(days=1)
    return deadline


def personal_id(user):
    if user and user.get("type") == "User" and not user.get("login", "").lower().endswith("[bot]"):
        uid = user.get("id")
        if type(uid) is int and uid > 0:
            return uid
    return None


def registrations(reactions):
    return len({uid for reaction in reactions if reaction.get("content") == foundation.JOIN
                and (uid := personal_id(reaction.get("user"))) is not None})


def tally(reactions):
    """Use current reactions, not a stream of change events. Never persist users."""
    people = defaultdict(set)
    for reaction in reactions:
        uid = personal_id(reaction.get("user"))
        emoji = reaction.get("content")
        if uid is not None and emoji in REACTIONS:
            people[uid].add(REACTIONS.index(emoji))
    counts = [0, 0, 0]
    invalid = 0
    for marks in people.values():
        if len(marks) == 1:
            counts[next(iter(marks))] += 1
        else:
            invalid += 1
    return counts, invalid


def ballot(counts, invalid, seed):
    if (len(counts) != 3 or any(type(n) is not int or n < 0 for n in [*counts, invalid])
            or not isinstance(seed, str)):
        raise ValueError("Invalid ballot")
    leaders = [i for i in range(3) if counts[i] == max(counts)]
    # The seed identifies a poll before it opens. The count order is always fixed.
    draw = seed + ":" + ",".join(map(str, counts))
    digest = hashlib.sha256(draw.encode()).hexdigest()
    choice = leaders[int(digest, 16) % len(leaders)] if any(counts) else None
    return dict(counts=counts, invalid=invalid, choice=choice,
                draw=draw if any(counts) and len(leaders) > 1 else None)


def write(path: Path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(content.rstrip() + "\n", encoding="utf-8")
    tmp.replace(path)


def save(path, data):
    write(path, json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False, sort_keys=True))


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


class Town:
    """One checkout = one active timeline. Historical turns never depend on new rules."""

    def __init__(self, root):
        self.root = Path(root)
        self.folder = self.root / "town"
        self.path = self.folder / "session.json"
        self.meta = load(self.path)
        if self.meta["format"] != 1:
            raise ValueError("Unsupported save format")
        self.current = self.day(self.meta["turn"])
        self.state = self.current["state"]
        if self.state["turn"] != self.meta["turn"]:
            raise ValueError("Mismatched turn")

        if self.state["turn"] == 0 and "/" in self.meta["repo"]:
            self.meta.setdefault("foundation", foundation.new())

    @property
    def founding(self):
        phase = self.meta.get("foundation")
        return (phase is not None and self.state["turn"] == 0 and
                not (phase["complete"] and foundation.eligible(self.state, phase["players"])))

    def save_settlement(self):
        if self.state["turn"] != 0 or self.meta["poll"] is not None:
            raise ValueError("Cannot change a settlement after voting begins")
        self.current["offer"] = engine.offer(self.state)
        save(self.folder / "days/0000.json", self.current)

    @classmethod
    def create(cls, root, repo="local"):
        folder = Path(root) / "town"
        folder.mkdir(parents=True, exist_ok=False)
        state = engine.initial()
        save(folder / "days/0000.json", {"state": state, "offer": engine.offer(state)})
        save(folder / "session.json", dict(format=1, repo=repo, turn=0, idle=0, poll=None,
                                           previous=None, parent=None, round=1))
        return cls(root)

    def commit(self):
        save(self.path, self.meta)

    def day(self, turn):
        if not 0 <= turn <= self.meta["turn"]:
            raise ValueError("No such turn")
        return load(self.folder / f"days/{turn:04}.json")

    @property
    def paused(self):
        return self.meta["idle"] >= 7

    @property
    def seed(self):
        return f'{self.meta["repo"]}/{self.state["turn"]+1}/{self.meta["round"]}'

    def resolve(self, expected, counts, invalid=0, closed_at=None):
        if self.founding:
            raise ValueError("The settlement is not ready to vote")
        if expected != self.state["turn"] + 1:
            raise ValueError("This vote does not belong to the next turn")
        result = ballot(counts, invalid, self.seed)
        if not any(counts) and self.paused:
            return False
        if engine.offer(self.state) != self.current["offer"]:
            raise ValueError("Rules changed while a vote was open")
        after, story = engine.advance(proposals.scene(self), result["choice"])
        if after["turn"] != expected:
            raise ValueError("Engine advanced an unexpected number of days")
        record = {"state": after, "story": story, "ballot": result,
                  "poll": self.meta["poll"], "closed_at": closed_at,
                  "offer": engine.offer(after)}
        save(self.folder / f"days/{expected:04}.json", record)
        self.meta.pop("first_bloom", None)
        self.meta.update(turn=expected, idle=0 if any(counts) else self.meta["idle"] + 1,
                         previous=self.meta["poll"], poll=None, round=1)
        self.commit()
        self.state, self.current = after, record
        return True

    def branch(self, turn, repo):
        """Activate an inherited checkout at a chosen point. Never run on its parent."""
        if repo.lower() == self.meta["repo"].lower():
            raise ValueError("Use a separate fork or local copy")
        old = self.meta
        moment = self.day(turn)
        if engine.offer(moment["state"]) != moment["offer"]:
            raise ValueError("This checkpoint needs its original game rules")
        # Only prune generated, future files from the child's copy.
        for item in (self.folder / "days").iterdir():
            match = re.fullmatch(r"(\d{4,})\.(json|png|md|en\.md)", item.name)
            if match and int(match[1]) > turn:
                item.unlink()
        self.meta = dict(format=1, repo=repo, turn=turn, idle=0, poll=None, previous=None,
                         parent={"repo": old["repo"], "turn": turn}, round=1)
        self.state, self.current = moment["state"], moment
        if not turn and "/" in repo:
            self.meta["foundation"] = foundation.new()
        self.commit()

    def fork_to(self, root, turn, repo):
        if not re.fullmatch(r"[a-zA-Z0-9._-]{1,60}", repo):
            raise ValueError("Use a simple timeline name")
        self.day(turn)
        target = Path(root) / "town"
        target.mkdir(parents=True, exist_ok=False)
        (target / "days").mkdir()
        # Point the child at the selected checkpoint from the outset.
        save(target / "session.json", dict(self.meta, turn=turn))
        for i in range(turn+1):
            for suffix in ("json", "md", "en.md", "png"):
                p = self.folder / f"days/{i:04}.{suffix}"
                if p.exists():
                    copy2(p, target / "days")
        child = Town(root)
        child.branch(turn, repo)
        return child
