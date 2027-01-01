"""Publish the village through the workflow bot on the default branch."""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime
from pathlib import Path

from . import engine, foundation, proposals
from .press import ballot_text, publish
from .town import ROME, Town, next_deadline, registrations, tally


class GitHub:
    def __init__(self, repo):
        self.repo = repo

    def private(self):
        # Fail closed. Never accept visibility from a workflow dispatch input.
        info = json.loads(subprocess.check_output(["gh", "api", f"repos/{self.repo}"], text=True))
        return info.get("private") is True

    def request(self, route, payload=None, pages=False):
        cmd = ["gh", "api", f"repos/{self.repo}/issues{route}"]
        data = None
        if payload is not None:
            data = json.dumps(payload)
            cmd += ["--method", "PATCH" if route else "POST", "--input", "-"]
        if pages:
            cmd += ["--paginate", "--slurp"]
        result = json.loads(subprocess.check_output(cmd, input=data, text=True))
        return [v for page in result for v in page] if pages else result

    def create_or_find(self, marker, title, body):
        # If a push failed after creating an issue, adopt only our bot's exact poll.
        polls = self.request("?state=open&per_page=100", pages=True)
        for issue in polls:
            if self.matches(issue, marker):
                return issue
        return self.request("", {"title": title, "body": body})

    @staticmethod
    def matches(issue, marker):
        return ("pull_request" not in issue and issue["user"]["login"] == "github-actions[bot]"
                and (issue.get("body") or "").startswith(marker + "\n"))

    def check(self, poll):
        issue = self.request(f"/{poll['number']}")
        if not self.matches(issue, poll["marker"]):
            raise ValueError("This is not a ForkTown ballot")
        return issue

    def reactions(self, poll):
        return tally(self.snapshot(poll))

    def snapshot(self, poll):
        if self.check(poll)["state"] != "open":
            raise ValueError("Poll closed outside ForkTown. Reopen or rerun it.")
        route = f"/{poll['number']}/reactions?per_page=100"
        votes = self.request(route, pages=True)
        if len(votes) >= 100:
            again = self.request(route, pages=True)
            if [r["id"] for r in votes] != [r["id"] for r in again]:
                raise ValueError("Voting changed across pages. Retry the close.")
        return votes

    def retire(self, poll, link, reason=None):
        issue = self.check(poll)
        if "<!-- forktown:retired -->" not in issue["body"]:
            note = ("**Voided / Annullata** · " + reason if reason else
                    f"[Results and news]({link.removesuffix('.md')}.en.md) · [Risultato e cronaca]({link})")
            if poll["marker"].startswith("<!-- forktown:registration:"):
                note = (f"**Settlement founded / Fondazione conclusa.** "
                        f"[Visit town]({link}/blob/main/README.en.md) · [Al borgo]({link})")
            body = issue["body"].replace(poll["marker"], poll["marker"]+"\n<!-- forktown:retired -->\n\n"+note, 1)
            self.request(f"/{poll['number']}", {"state": "closed", "body": body})


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def checkpoint(town, message):
    publish(town)
    git("add", "--", "town", "README.md", "README.en.md")
    if git("diff", "--cached", "--name-only"):
        git("commit", "-m", message)
        git("push", "origin", "HEAD:refs/heads/" + os.environ["DEFAULT_BRANCH"])
    return git("rev-parse", "HEAD")


def gather(town, api, now, action, persist):
    """Refresh enrollment on sync, but only an evening roll call can unlock the ballot."""
    if action in ("close", "rerun"):
        raise ValueError("Voting has not started yet")
    if town.meta["poll"] is not None:
        raise ValueError("Archive the premature ballot before starting registration")
    phase = town.meta["foundation"]
    if not phase["register"]:
        marker, title, body = foundation.registration(api.repo)
        issue = api.create_or_find(marker, title, body)
        if not api.matches(issue, marker):
            raise ValueError("Unexpected registration owner")
        opened = datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00")) if issue.get("created_at") else now
        phase["opened_on"] = opened.astimezone(ROME).date().isoformat()
        phase["register"] = dict(number=issue["number"], url=issue["html_url"], marker=marker)
    players = registrations(api.snapshot(phase["register"]))
    if action == "count" and players == phase["players"]:
        return
    phase["players"] = players
    if action == "daily":
        foundation.evening(town, now.astimezone(ROME))
    town.commit()
    # Persist readiness before retiring the registration. A retry can open the same vote.
    persist(town, "Refresh founder count" if action == "count" else "Update settlement and founder count")
    print("Founders", phase["players"], "trades", len(town.state.get("roles", [])))


def sync(town, api, now, action="sync", expected="", reason="", persist=checkpoint):
    """Persist the result BEFORE mutating issues. A retry resumes publication."""
    repo = api.repo
    if action == "close" and not api.private():
        raise ValueError("Early counts are restricted to private rehearsals")
    if town.meta["repo"].casefold() != repo.casefold():
        if action != "activate":
            print("Dormant fork. Choose activate and an inherited turn first.")
            return
        town.branch(int(expected), repo)
    elif action == "activate":
        raise ValueError("Only a new fork may be activated")
    if action == "count":
        # A delayed recount must never create a register or resume an interrupted ballot.
        phase = town.meta.get("foundation")
        if (not foundation.is_live(repo) or not town.founding or phase["complete"]
                or not phase["register"] or town.meta["poll"] is not None or api.private()):
            return
    if town.current["offer"] != engine.offer(town.state):
        raise ValueError("The live ballot is pinned to different rules. Restore the rules before publishing.")
    if town.founding:
        gather(town, api, now, action, persist)
        if action == "count" or town.founding:
            return
    if proposals.first_bloom(town, now.astimezone(ROME).date()):
        town.commit()
        persist(town, "Celebrate the first New Year blossom")
    poll = town.meta["poll"]
    url = f"https://github.com/{repo}"
    phase = town.meta.get("foundation")
    if phase and phase["register"]:
        api.retire(phase["register"], url)
        phase["archived_number"] = phase["register"]["number"]
        phase["register"] = None
        town.commit()
    if poll:
        evening = foundation.evening_date(now.astimezone(ROME))
        if action in ("close", "rerun"):
            if str(poll["number"]) != expected:
                raise ValueError("Confirm the currently open issue number")
        elif (action != "daily" or now < datetime.fromisoformat(poll["due"])
              or (town.paused and (not evening or poll.get("last_check", "") >= evening))):
            print("Poll already open", poll["url"])
            return
        if action == "rerun":
            if not reason.strip() or len(reason)>300:
                raise ValueError("Give a public reason, up to 300 characters")
            # A voided ballot changes only the poll round, never the state of the game.
            town.meta.update(poll=None, previous=poll, round=town.meta["round"] + 1,
                             void_reason=reason.strip())
            town.commit()
        else:
            counts, invalid = api.reactions(poll)
            stamp = datetime.now(ROME).isoformat(timespec="seconds")
            if not town.resolve(town.state["turn"] + 1, counts, invalid, stamp):
                if evening:
                    poll["last_check"] = evening
                    town.commit()
                    persist(town, "Record paused village check")
                print("Dormant town. No valid votes.")
                return
        rev = persist(town, f"Record ballot #{poll['number']} before publishing the next vote")
    elif action in ("close", "rerun"):
        raise ValueError("No current ballot. Use sync.")
    else:
        # Also re-enter here after an interrupted close.
        rev = persist(town, "Prepare valley")
    previous = town.meta["previous"]
    if previous:
        journal = f"{url}/blob/{rev}/town/days/{town.state['turn']:04}.md"
        api.retire(previous, journal, town.meta.pop("void_reason", None))
    due = next_deadline(now)
    deadline = due.strftime("%d/%m/%Y · %H:%M")
    marker = f"<!-- forktown:v1:{town.seed} -->"
    title, body = ballot_text(town, deadline, marker, f"{url}/blob/{rev}/town/valley.png?raw=1")
    issue = api.create_or_find(marker, title, body)
    if not api.matches(issue, marker):
        raise ValueError("Unexpected poll owner")
    # Use the actual opening time, even on a retry after an interrupted push.
    if not town.paused:
        original = next(s for s in issue["body"].splitlines() if s.startswith("📅 "))
        deadline = original[2:].split(" · Europe/Rome")[0]
        due = datetime.strptime(deadline, "%d/%m/%Y · %H:%M").replace(tzinfo=ROME)
    if issue.get("created_at"):
        opened = datetime.fromisoformat(issue["created_at"].replace("Z", "+00:00"))
        minimum = next_deadline(opened)
        if town.paused:
            due = minimum
            deadline = due.strftime("%d/%m/%Y · %H:%M")
        elif due < minimum:
            # Issue creation itself may have crossed the minimum-duration boundary.
            due = minimum
            previous_deadline = deadline
            deadline = due.strftime("%d/%m/%Y · %H:%M")
            corrected = issue["body"].replace(original, original.replace(previous_deadline, deadline), 1)
            api.request(f"/{issue['number']}", {"body": corrected})
    town.meta.update(previous=None, poll=dict(number=issue["number"], url=issue["html_url"],
                     deadline=deadline, due=due.isoformat(), marker=marker))
    town.commit()
    persist(town, f"Open ballot #{issue['number']} for turn {town.state['turn']+1}")
    print("Vote", issue["html_url"])


def main():
    if os.environ.get("GITHUB_REF") != "refs/heads/" + os.environ["DEFAULT_BRANCH"]:
        raise ValueError("Run on the default branch")
    repo = os.environ["GITHUB_REPOSITORY"]
    git("config", "user.name", "github-actions[bot]")
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    sync(Town(Path.cwd()), GitHub(repo), datetime.now(ROME), os.environ["COMMAND"],
         os.environ.get("NUMBER", ""), os.environ.get("REASON", ""))


if __name__ == "__main__":
    main()
