"""Read-only check of the last completed Rome evening, independent of the publisher."""
from __future__ import annotations

import os
from datetime import datetime, time, timedelta
from pathlib import Path

from . import foundation
from .github import GitHub
from .town import ROME, Town


def check(town, api, now):
    if town.meta["repo"].casefold() != api.repo.casefold():
        print("Dormant fork. No checks until activation.")
        return
    local = now.astimezone(ROME)
    # Do not alert during overnight retries or while today's evening is still in progress.
    target = local.date() - timedelta(days=2 if local.hour < 6 else 1)
    expected = target.isoformat()
    phase = town.meta.get("foundation", {})
    poll = town.meta["poll"]
    if town.founding:
        if poll or not phase["register"]:
            raise ValueError("Expected a single registration issue")
        current = phase["register"]
        if phase.get("opened_on", "") <= expected and (phase["last_evening"] or "") < expected:
            raise ValueError(f"Missed roll call for {expected} in Rome. Check ForkTown daily runs.")
        roles = town.state.get("roles", [])
        if (roles != list(foundation.JOBS)[:len(roles)] or town.state["population"] != 10 + len(roles)
                or town.state["food"] != 70 + 7 * len(roles)):
            raise ValueError("Settlement totals or trades disagree")
    else:
        if not poll or phase.get("register") or town.meta["previous"]:
            raise ValueError("Publication interrupted. Review the saved count and run sync.")
        current = poll
        if datetime.fromisoformat(poll["due"]) <= datetime.combine(target, time(21), ROME):
            if not town.paused or poll.get("last_check", "") < expected:
                raise ValueError(f"Overdue vote or missing pause check for {expected}")
    if api.check(current)["state"] != "open":
        raise ValueError("The saved issue is closed")
    for name in ("README.md", "README.en.md"):
        if current["url"] not in (town.root / name).read_text(encoding="utf-8"):
            raise ValueError(f"Missing current issue in {name}")
    print(f"Checked through {expected} Europe/Rome. Turn {town.state['turn']}, issue #{current['number']}.")


if __name__ == "__main__":
    check(Town(Path.cwd()), GitHub(os.environ["GITHUB_REPOSITORY"]), datetime.now(ROME))
