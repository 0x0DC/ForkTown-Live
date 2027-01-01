"""Citizen ideas live in GitHub Issues. Only reviewed events can affect the map."""
from __future__ import annotations

from datetime import date


def links(repo, lang):
    """Always use this village's own board, including after fork activation."""
    root = f"https://github.com/{repo}/issues"
    if lang == "it":
        template, action, board = "proposta", "Proponi un’idea", "Bacheca"
    else:
        template, action, board = "proposal", "Suggest an idea", "Noticeboard"
    return (f"**[💡 {action}]({root}/new?template={template}.yml)** · "
            f"[{board}]({root}?q=is%3Aissue%20label%3Aproposal)")


def board(repo, lang):
    if "/" not in repo:
        return []
    if lang == "it":
        title = "Proposte dei cittadini"
        note = ("Puoi proporre un evento, un’opera o una regola anche durante la fondazione. "
                "Lascia 👍 sul primo messaggio per sostenere un’idea. "
                "Il sostegno è separato dal voto. I responsabili valutano e provano le proposte prima di integrarle.")
    else:
        title = "Citizen proposals"
        note = ("Suggest an event, a building project or a rule, even before the village has a name. "
                "React with 👍 on the opening post to support an idea. "
                "Support is separate from voting. Maintainers review and test proposals before adding them to the game.")
    return ["### " + title, links(repo, lang), note]


def plant(town, issue):
    """Apply the founder's one-off event at release. Never parse an author's issue as game input."""
    repo = town.meta["repo"]
    if not town.founding or town.meta["poll"] or "/" not in repo:
        raise ValueError("Plant during settlement, before the naming vote")
    issue_number = issue.get("number")
    if type(issue_number) is not int or issue_number < 1:
        raise ValueError("Expected the issue number of the accepted proposal")
    if issue_number == (town.meta["foundation"].get("register") or {}).get("number"):
        raise ValueError("The registration issue is not a proposal")
    url = f"https://github.com/{repo}/issues/{issue_number}"
    labels = {item["name"] for item in issue.get("labels", [])}
    # This one commemorative planting is signed by the village founder.
    # Other citizens can submit proposals without being repository owners.
    author = (issue.get("user") or {}).get("login", "")
    if ("pull_request" in issue or issue.get("html_url") != url
            or not {"proposal", "accepted"} <= labels or author.casefold() != repo.split("/")[0].casefold()):
        raise ValueError("Expected the founder’s accepted proposal in this village")
    if "new_year_tree" in town.state:
        if town.state["new_year_tree"]["proposal"] != url:
            raise ValueError("The first proposal already has a tree")
        return
    town.state["new_year_tree"] = dict(proposal=url, planted_on="2027-01-01", stage="seed")
    grow(town.state, False)
    town.save_settlement()


def grow(state, founded):
    tree = state.get("new_year_tree")
    if not tree or tree["stage"] in ("tree", "blossom"):
        return False
    roles = state.get("roles", ())
    stage = ("tree" if founded else "sapling" if "medic" in roles else
             "sprout" if "scout" in roles else "seed")
    if stage == tree["stage"]:
        return False
    tree["stage"] = stage
    return True


def first_bloom(town, today):
    """Show the anniversary even during a long pause, without rewriting the last newspaper."""
    tree = town.state.get("new_year_tree")
    if (tree and tree["stage"] == "tree" and today >= date(2028, 1, 1)
            and "first_bloom" not in town.meta):
        town.meta["first_bloom"] = today.isoformat()
        return True
    return False


def scene(town):
    """A bloom between turns belongs to the live map until the next turn records it."""
    if "first_bloom" not in town.meta:
        return town.state
    tree = dict(town.state["new_year_tree"], stage="blossom", bloomed_on=town.meta["first_bloom"])
    return dict(town.state, new_year_tree=tree)


STAGES = {
    "seed": (
        "Cerca il cartello rosso a sinistra del ponte. Accanto c’è un seme dorato. "
        "Quando arriverà l’esploratore, spunterà il primo germoglio.",
        "Look for the red sign to the left of the bridge. A golden seed lies beside it. "
        "The first shoot will appear when the scout arrives."),
    "sprout": (
        "L’esploratore ha scorto due foglie accanto al cartello rosso. All’arrivo del medico avremo un alberello.",
        "The scout spotted two leaves by the red sign. When the medic arrives, the shoot will become a sapling."),
    "sapling": (
        "Il medico ha legato l’alberello a un tutore. Diventerà adulto all’apertura del voto sul nome.",
        "The medic tied the sapling to a stake. It will grow into a tree when the naming vote opens."),
    "tree": (
        "Il borgo è fondato. Sotto l’albero c’è posto per una panchina e, a quanto pare, per tre oche. "
        "La prima fioritura è attesa dal 1° gennaio 2028.",
        "The village is founded. There’s room under the tree for a bench and, apparently, three geese. "
        "The first blossoms are due from 1 January 2028."),
    "blossom": (
        "L’albero di Capodanno è fiorito. Ada ha messo il primo petalo tra le pagine del giornale.",
        "The New Year tree has blossomed. Ada pressed the first petal between the pages of the village paper."),
}


def plaque(town, lang):
    tree = scene(town).get("new_year_tree")
    if not tree:
        return []
    it = lang == "it"
    title = "Un seme per il 2027" if it else "A seed for 2027"
    # Credit the original village, including in its forks, without collecting player profiles.
    founder = tree["proposal"].split("/")[3]
    credit = (f"Prima proposta · Piantato da {founder} il 1° gennaio 2027" if it
              else f"First proposal · Planted by {founder} on 1 January 2027")
    return [f"### 🌱 [{title}]({tree['proposal']})", STAGES[tree["stage"]][int(not it)], f"*{credit}*"]
