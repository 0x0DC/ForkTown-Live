"""Pre-game settlement. A human registration and a simulated resident are different."""
from __future__ import annotations

from datetime import datetime, timedelta

MIN_PLAYERS = 10
JOIN = "hooray"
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
    if settle(town.state):
        town.save_settlement()
    phase["complete"] = eligible(town.state, phase["players"])


def registration(repo):
    marker = f"<!-- forktown:registration:v1:{repo} -->"
    title = "🏡 ForkTown · Unisciti ai fondatori / Join the founders"
    body = f"""{marker}

## Entra nel borgo

Aggiungi **🎉** al primo messaggio di questa pagina per iscriverti. Rimuovi la reazione per ritirarti prima dell’apertura del voto. Basta un account personale. Le altre reazioni e i commenti non contano.

Ogni sera dalle **21, ora di Roma**, controlliamo le iscrizioni. Servono **{MIN_PLAYERS} giocatori reali** e cinque mestieri assegnati automaticamente agli abitanti simulati. Il contadino, il falegname, il costruttore, l’esploratore e il medico arrivano uno alla volta. I partecipanti non devono scegliere un mestiere.

Quando entrambe le condizioni sono soddisfatte, si apre una nuova Issue per scegliere il nome. Questa pagina raccoglie solo iscrizioni. GitHub mostra le reazioni a chi ha accesso al repository. Il gioco conserva il totale, senza nomi o identificativi.

[Segui la fondazione](https://github.com/{repo}#readme)

## Join the settlement

React with **🎉** on this opening post to sign up. Remove the reaction to withdraw before voting opens. Each personal account counts once. Comments and other reactions do not count.

Each evening from **21:00 Europe/Rome** we check for **{MIN_PLAYERS} real players** and five trades assigned automatically to simulated residents. A farmer, carpenter, builder, scout and medic arrive one at a time. Players need not choose a job.

Once both requirements are met, a separate naming ballot opens. This issue is for registration only. Reactions are visible on GitHub to people with access. The game saves only the total, without names or identifiers.

[Track the settlement](https://github.com/{repo}/blob/main/README.en.md)"""
    return marker, title, body


def bulletin(town, lang):
    phase = town.meta["foundation"]
    roles = town.state.get("roles", [])
    players = phase["players"]
    it = lang == "it"
    def tr(a, b):
        return a if it else b
    enrolled = phase["register"]
    lines = ["# ForkTown · " + tr("La fondazione", "Founding the village"),
             tr("[English](README.en.md) · Beta", "[Italiano](README.md) · Beta"),
             tr("Un gioco cooperativo su GitHub. Ogni giorno scegliamo insieme come far crescere il borgo. "
                "Con un fork puoi ripartire da una decisione passata e scoprire un altro futuro.",
                "A cooperative game on GitHub. Each day we choose how the village grows. "
                "Fork a past decision to explore a different future."),
             tr("### Un posto nella valle", "### A place in the valley"),
             tr("Ada ha portato il pane. Nilo ha piantato un cartello ancora senza nome. "
                "Prima di sceglierlo, serve una comunità.",
                "Ada brought bread. Nilo put up a sign with no name yet. "
                "Before we name this place, we need a community.")]
    if enrolled:
        lines.append(f"**[🎉 {tr('Iscriviti al borgo', 'Join the village')} →]({enrolled['url']})**  ·  " +
                     tr("Metti una 🎉 sul primo messaggio.", "React with 🎉 on the opening post."))
    count = sum(key in roles for key in JOBS)
    lines += [f"**{players}/{MIN_PLAYERS}** " + tr("giocatori reali iscritti", "real players registered") +
              f"  ·  **{count}/{len(JOBS)}** " + tr("mestieri coperti", "trades filled"),
              tr("Dalle 21, ora di Roma, il borgo riconta le iscrizioni e accoglie un nuovo abitante "
                 "a sera fino al quinto mestiere. Al primo controllo serale con entrambi i requisiti "
                 "si apre il voto sul nome.",
                 "From 21:00 Europe/Rome, we recount registrations and welcome one new resident per evening "
                 "until all five trades are filled. The first evening check with both requirements "
                 "met opens the naming ballot."),
              "![ForkTown](town/valley.png)",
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
