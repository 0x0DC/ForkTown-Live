"""Pre-game settlement. A human registration and a simulated resident are different."""
from __future__ import annotations

from datetime import datetime, timedelta

from . import proposals

MIN_PLAYERS = 10
JOIN = "hooray"
LIVE_REPO = "0x0DC/ForkTown-Live"
LIVE_MAP = "https://0x0dc.github.io/ForkTown-Live/"
# Key, Italian profession and duty, English profession and duty. Order of arrival matters.
JOBS = {
    "farmer": ("Contadino", "Coltiva la terra e prepara i raccolti.",
               "Farmer", "Tends the fields and prepares the harvest."),
    "carpenter": ("Falegname", "Prepara le assi per le nuove case.",
                  "Carpenter", "Cuts planks for new homes."),
    "builder": ("Costruttore", "Costruisce un rifugio per chi arriva.",
                "Builder", "Builds shelter for new arrivals."),
    "scout": ("Esploratore", "Segna i sentieri sicuri della valle.",
              "Scout", "Marks safe trails across the valley."),
    "medic": ("Medico", "Apre il primo presidio di cura.",
              "Medic", "Opens the first aid station."),
}


def is_live(repo):
    return repo.casefold() == LIVE_REPO.casefold()


def map_link(lang):
    if lang == "en":
        return f"**[🗺️ Explore the interactive map]({LIVE_MAP}?lang=en)**"
    return f"**[🗺️ Esplora la mappa interattiva]({LIVE_MAP})**"


def new():
    return {"register": None, "players": 0, "last_evening": None, "complete": False}


def eligible(state, players):
    return players >= MIN_PLAYERS and JOBS.keys() <= set(state.get("roles", []))


def settle(state):
    """Add at most one villager. No ordinary turn, empty vote or harvest."""
    roles = state.setdefault("roles", [])
    for job in JOBS:
        if job not in roles:
            roles.append(job)
            state["population"] += 1
            state["food"] += 7
            state["founding_population"] = state["population"]
            state["baseline"] = {key: state[key] for key in state["baseline"]}
            return job
    return None


def evening_date(local: datetime):
    """A late retry before 06:00 Rome belongs to yesterday's roll call."""
    if local.hour >= 21:
        return local.date().isoformat()
    if local.hour < 6:
        return (local.date() - timedelta(days=1)).isoformat()
    return None


def evening(town, local: datetime):
    """Exactly one scheduled roll call per Rome evening. Never catch up in bulk."""
    phase = town.meta["foundation"]
    today = evening_date(local)
    if (not today or today < phase.get("opened_on", "") or
            (phase["last_evening"] or "") >= today or phase["complete"]):
        return
    phase["last_evening"] = today
    arrival = settle(town.state)
    phase["complete"] = eligible(town.state, phase["players"])
    grew = proposals.grow(town.state, phase["complete"])
    if arrival or grew:
        town.save_settlement()


def signup_steps(lang, *, on_issue=False):
    """Keep instructions consistent on the village page and the opening issue."""
    if lang == "en":
        where = "this opening post" if on_issue else "the opening post of the sign-up issue"
        return (
            f"1. Sign in to GitHub and scroll to the bottom of **{where}**.\n"
            "2. **React with 🎉** using the button under the post, or choose 🎉 from the smiley menu.\n"
            "3. If 🎉 is already highlighted for you, **you’re signed up**. Selecting it again cancels your sign-up.\n\n"
            "**A comment containing 🎉 won’t register you.** Reactions on replies don’t count either. "
            "The README total updates at the next check."
        )
    where = "di questo messaggio" if on_issue else "del primo messaggio nella pagina di iscrizione"
    return (
        f"1. Accedi a GitHub e scorri fino alla fine **{where}**.\n"
        "2. **Aggiungi la reazione 🎉**. Premi il pulsante 🎉 oppure scegli 🎉 dal menu della faccina.\n"
        "3. Se 🎉 è già evidenziata per il tuo account, **sei iscritto**. Premendola di nuovo ritiri l’iscrizione.\n\n"
        "**Scrivere 🎉 in un commento non ti iscrive.** Anche le reazioni alle risposte sono escluse. "
        "Il totale nel README si aggiorna al controllo successivo."
    )


def registration(repo):
    marker = f"<!-- forktown:registration:v1:{repo} -->"
    title = "🏡 ForkTown · Join the founders / Unisciti ai fondatori"
    maps = f"{map_link('en')} · {map_link('it')}\n\n" if is_live(repo) else ""
    body = f"""{marker}

## English

{signup_steps("en", on_issue=True)}

## Italiano

{signup_steps("it", on_issue=True)}

---

**[Track the village](https://github.com/{repo}/blob/main/README.en.md)** · The naming vote opens in a separate issue at the first evening check with **{MIN_PLAYERS} players and all five trades**. Checks start at 21:00 Rome time. Each personal account counts once. Reactions are visible on GitHub. The game saves only the total.

**[Segui il borgo](https://github.com/{repo}#readme)** · Al primo controllo serale con **{MIN_PLAYERS} giocatori e tutti e cinque i mestieri** si apre una nuova pagina per votare il nome. I controlli iniziano alle 21, ora di Roma. Ogni account personale conta una volta. Le reazioni sono visibili su GitHub. Il gioco salva solo il totale.

{maps}**↓ React here with 🎉 · Aggiungi qui la reazione 🎉 ↓**"""
    return marker, title, body


def bulletin(town, lang):
    phase = town.meta["foundation"]
    roles = town.state.get("roles", [])
    players = phase["players"]
    it = lang == "it"
    def tr(a, b):
        return a if it else b
    enrolled = phase["register"]
    lines = [tr("Un gioco cooperativo su GitHub. Ogni giorno scegliamo insieme come far crescere il borgo. "
                "Con un fork puoi ripartire da una decisione passata e scoprire un altro futuro.",
                "A cooperative game on GitHub. Each day we choose how the village grows. "
                "Fork a past decision to explore a different future."),
             tr("### Un posto nella valle", "### A place in the valley"),
             tr("Ada ha portato il pane. Nilo ha piantato un cartello ancora senza nome. "
                "Prima di sceglierlo, serve una comunità.",
                "Ada brought bread. Nilo put up a sign with no name yet. "
                "Before we name this place, we need a community.")]
    if enrolled:
        lines += [f"**[🎉 {tr('Iscriviti al borgo', 'Join the village')} →]({enrolled['url']})**",
                  signup_steps(lang)]
    count = sum(key in roles for key in JOBS)
    if is_live(town.meta["repo"]):
        lines += [tr("Ada ti aspetta sul ponte. Sulla mappa si accende una lanterna per iscritto, "
                     "senza nomi, fino a dieci. Dall’undicesimo appare anche una corona di stelle. "
                     "Il conteggio è previsto ogni 30 minuti circa, con possibili ritardi.",
                     "Ada welcomes everyone at the bridge. The map shows one lantern per player up to ten, "
                     "with no names attached. A ring of stars appears when eleven or more players sign up. "
                     "We check sign-ups about every 30 minutes. Updates may be delayed.")]
    lines += [f"**{players}/{MIN_PLAYERS}** " + tr("giocatori reali iscritti", "real players registered") +
              f"  ·  **{count}/{len(JOBS)}** " + tr("mestieri coperti", "trades filled"),
              tr("Dalle 21, ora di Roma, il borgo riconta le iscrizioni e accoglie un nuovo abitante "
                 "a sera fino al quinto mestiere. Al primo controllo serale con entrambi i requisiti "
                 "si apre il voto sul nome.",
                 "From 21:00 Europe/Rome, we recount registrations and welcome one new resident per evening "
                 "until all five trades are filled. The first evening check with both requirements "
                 "met opens the naming ballot."),
              "![ForkTown](town/valley.png)",
              *proposals.plaque(town, lang),
              tr("### Gli abitanti simulati", "### Simulated residents"),
              tr("Ogni nuovo abitante porta sette razioni. Il cibo resta al sicuro fino al primo turno. "
                 "Gli abitanti simulati non contano come giocatori.",
                 "Each arrival brings seven rations. Food stays untouched until the first turn. "
                 "Simulated residents do not count as players.")]
    table = [tr("| Mestiere | Compito | Stato |", "| Trade | Duty | Status |"), "|---|---|---|"]
    for job, row in JOBS.items():
        name, duty = row[:2] if it else row[2:]
        status = tr("Presente", "Here") if job in roles else tr("In arrivo", "Expected")
        table.append(f"| {name} | {duty} | {status} |")
    lines.append("\n".join(table))
    return lines
