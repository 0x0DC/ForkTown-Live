"""Bilingual publications, generated only from the saved town and aggregate votes."""
from __future__ import annotations

from . import __version__, art, engine, foundation, proposals
from .town import write

MARKS = ("👍", "❤️", "🚀")
FIELDS = ("population", "food", "wood", "coins", "joy")
IT = ("Abitanti", "Cibo", "Legname", "Monete", "Felicità")
EN = ("People", "Food", "Wood", "Coins", "Happiness")
SEASONS = {"spring": ("Primavera", "Spring"), "summer": ("Estate", "Summer"),
           "autumn": ("Autunno", "Autumn"), "winter": ("Inverno", "Winter")}


def display(state, lang, before=None):
    labels = IT if lang == "it" else EN
    values = []
    for field, label in zip(FIELDS, labels):
        delta = state[field] - before[field] if before else 0
        diff = f" ({delta:+})" if delta else ""
        values.append(f"{label} **{state[field]}**{diff}")
    return " · ".join(values)


def options(offer, lang):
    return "\n\n".join(f"{mark} **{item['label'][lang]}**  ·  {item['effect'][lang]}"
                       for mark, item in zip(MARKS, offer["options"]))


def ballot_text(town, deadline, marker, image):
    offer = town.current["offer"]
    day = town.state["turn"] + 1
    title = f"🗳️ {town.state['name']} · {day:02d} · {offer['title']['en']} / {offer['title']['it']}"
    lines = [marker,
             "**React once to this post.** Remove your old reaction before the count to switch. "
             "Multiple choices invalidate your vote.\n\n"
             "**Una sola reazione a questo messaggio.** Puoi cambiarla fino allo scrutinio. "
             "Più scelte annullano il voto.",
             "📅 " + deadline + " · Europe/Rome · Chiusura prevista / Target close"
             if not town.paused else "⏸ Pausa · Vota per riprendere / Vote to resume at the next check"]
    for lang in ("en", "it"):
        lines += ["## Italiano" if lang == "it" else "## English",
                  "### " + offer["title"][lang], offer["hint"][lang], options(offer, lang),
                  display(town.state, lang)]
    lines += [f"![Valle / Valley]({image})", f"Sorteggio / Tie seed · `{town.seed}`"]
    return title, "\n\n".join(lines)


def report(town, n, *, english=False):
    day = town.day(n)
    before = town.day(n-1)
    result = day["ballot"]
    choice = result["choice"]
    story = day["story"]
    s = day["state"]
    if english:
        sections = [f"# The Valley Post · {s['name']} · Turn {n:02d}",
                    f"[Play](../../README.en.md) · [Archive](../README.en.md) · [JSON]({n:04}.json) · [Italiano]({n:04}.md)"]
    else:
        sections = [f"# {s['name']} · {n:02d}", f"**[Italiano](#italiano) · [English]({n:04}.en.md)**",
                    f"[Archivio / Archive](../README.md) · [JSON]({n:04}.json)"]
    languages = ("en",) if english else ("it", "en")
    for lang in languages:
        winner = (("Nessuna scelta" if lang == "it" else "No decision") if choice is None
                  else MARKS[choice] + " " + before["offer"]["options"][choice]["label"][lang])
        if not english:
            sections.append("## Italiano" if lang == "it" else "## English")
        sections += [("## " if english else "### ") + story["title"][lang], story["body"][lang],
                     before["offer"]["title"][lang] + " → **" + winner + "**",
                     display(s, lang, before["state"])]
        if english:
            sections += [f"![The valley on turn {n}]({n:04}.png)"]
        elif lang == "it":
            sections += [f"![Mappa del turno {n} / Turn {n}]({n:04}.png)"]
    sections.append("## Voting results" if english else "## Urne / Ballot")
    sections.extend(options(before["offer"], lang) for lang in languages)
    invalid = "Invalid" if english else "Nulle / Invalid"
    sections.append(" · ".join(f"{m} {v}" for m, v in zip(MARKS, result["counts"]))
                    + f" · {invalid} {result['invalid']}")
    if result["draw"]:
        label = "Reproducible draw" if english else "Sorteggio verificabile / Reproducible draw"
        sections += [f"{label} · SHA-256 of `{result['draw']}`"
                     " · SHA-256 mod N · 👍 ❤️ 🚀"]
    if day["poll"]:
        label = "Poll" if english else "Votazione / Poll"
        sections += [f"[{label}]({day['poll']['url']}) · {day['closed_at']}"]
    return "\n\n".join(sections)


def archive(town, *, english=False):
    n = town.state["turn"]
    if english:
        lines = ["# The Valley Post · Archive", "[Play in English](../README.en.md) · [Italiano](README.md)",
                 "[The founding map](days/0000.png)"]
        if not n:
            lines.append("The first issue will appear here after the vote to name the village.")
    else:
        lines = ["# Archivio · Archive", "ForkTown · [Italiano](../README.md) · [English](README.en.md)",
                 "[Fondazione / Foundation](days/0000.png)"]
    if "new_year_tree" in town.state:
        title = "1 January 2027 · A seed for 2027" if english else "1° gennaio 2027 · Un seme per il 2027"
        lines.append(f"🌱 [{title}]({town.state['new_year_tree']['proposal']})")
    for end in range((n+6)//7*7, 0, -7):
        start = end - 6
        stop = min(end, n)
        lines.append(f"## {start:02} → {stop:02}")
        if end == stop:
            last = town.day(stop)["state"]
            first = town.day(start-1)["state"]
            if english:
                lines += ["**Week in review**", display(last, "en", first)]
            else:
                lines += ["**La settimana / Week in review**", display(last, "it", first),
                          display(last, "en", first)]
        rows = []
        for i in range(stop, start-1, -1):
            story = town.day(i)["story"]["title"]
            if english:
                rows.append(f"- [{i:02} · {story['en']}](days/{i:04}.en.md)")
            else:
                rows.append(f"- [{i:02} · {story['it']} / {story['en']}](days/{i:04}.md)")
        lines.append("\n".join(rows))
    return "\n\n".join(lines)


def front(town, lang, *, embedded=False):
    s, offer, poll = town.state, town.current["offer"], town.meta["poll"]
    it = lang == "it"
    def tr(a, b):
        return a if it else b
    n = s["turn"]
    stage = (tr("La fondazione", "Founding the village") if town.founding else
             f"{tr('Turno', 'Turn')} {n+1:02}")
    heading = (["## " + tr("Italiano", "English")] if embedded else
               ["# ForkTown · " + stage, tr("[English](README.en.md)", "[Italiano](README.md#italiano)")])
    if foundation.is_live(town.meta["repo"]):
        heading.append(foundation.map_link(lang))
    season = engine.SEASONS[(n // 7) % len(engine.SEASONS)]
    lines = [f"**{s['name']}**  ·  " + SEASONS[season][int(not it)],
             "### " + offer["title"][lang], offer["hint"][lang]]
    if poll:
        lines += [f"**[🗳️ {tr('Vota su GitHub', 'Vote on GitHub')} →]({poll['url']})**  ·  "
                  + (tr("In pausa, vota per ripartire", "Paused, vote to resume") if town.paused
                     else tr("Chiusura prevista", "Target close") + " " + poll["deadline"] + " · Europe/Rome")]
    else:
        lines += [tr("Votazione in preparazione.", "Preparing the next ballot.")
                  if "/" in town.meta["repo"] else tr("Simulazione locale", "Local simulation")]
    lines += [options(offer, lang)]
    if poll:
        lines += [tr("Scegli una sola reazione sul messaggio iniziale. Puoi cambiarla prima della chiusura.",
                     "Leave a single reaction on the opening post. You can change it until the vote closes.")]
    lines += [tr("![La valle di ForkTown](town/valley.png)", "![ForkTown valley](town/valley.png)")]
    if any(item.get("building") for item in offer["options"]):
        lines += [tr("*Il lotto evidenziato ospiterà l’opera scelta.*",
                     "*The highlighted plot is reserved for the winning project.*")]
    lines += [display(s, lang, town.day(n-1)["state"] if n else None)]
    if town.founding:
        lines = foundation.bulletin(town, lang) + [display(s, lang)]
    elif n:
        news = town.current["story"]
        path = tr(f"{n:04}.md#italiano", f"{n:04}.en.md")
        lines += ["### " + tr("La voce del borgo", "The Valley Post"),
                  f"**[{news['title'][lang]}](town/days/{path})**", news["body"][lang]]
    else:
        lines += [tr("Il borgo è pronto. Scegliamo il nome e scriviamo insieme la sua storia.",
                     "The village is ready. Let’s name it and write its story together.")]
    if not town.founding:
        lines += proposals.plaque(town, lang)
    lines += proposals.board(town.meta["repo"], lang)
    if town.meta["parent"]:
        parent = town.meta["parent"]
        lines += [tr("Bivio", "Branched from") + f" · {parent['repo']} · {parent['turn']:02}"]
    lines += ["---", tr("[Archivio e settimane](town/README.md) · [Due città, un bivio](docs/demo/README.md) · "
                       "[Regole e fork](docs/play.md#italiano) · [Progetto](docs/design.it.md) · [Contribuisci](CONTRIBUTING.md)",
                       "[Archive and weekly reports](town/README.en.md) · [Two timelines](docs/demo/README.en.md) · "
                       "[Rules and forks](docs/play.md#english) · [Game design](docs/design.en.md) · [Contribute](CONTRIBUTING.md)"),
              f"ForkTown {__version__} · [MIT](LICENSE) · [Art & text CC BY 4.0](CREDITS.md)"]
    if "/" not in town.meta["repo"]:
        lines = lines[:-3] + [tr("[Archivio e settimane](town/README.md)", "[Archive and weeks](town/README.en.md)")]
    return "\n\n".join(heading + lines)


def home(town):
    """GitHub displays one README. Keep both editions visible from the repository root."""
    stage = ("La fondazione / Founding the village" if town.founding
             else f"Turno / Turn {town.state['turn'] + 1:02}")
    links = "**[Italiano](#italiano) · [English](README.en.md)**"
    issue = town.meta["foundation"]["register"] if town.founding else town.meta["poll"]
    if issue:
        action = "🎉 Iscriviti / Join the village" if town.founding else "🗳️ Vota / Vote"
        links += f"  ·  **[{action}]({issue['url']})**"
    if "/" in town.meta["repo"]:
        links += "  ·  [💡 Proposte](#proposte-dei-cittadini) / [Proposals](#citizen-proposals)"
    return "\n\n".join([
        "# ForkTown · " + stage, links,
        front(town, "it", embedded=True), "---", front(town, "en", embedded=True),
    ])


def publish(town):
    n = town.state["turn"]
    folder = town.folder
    frame = folder / f"days/{n:04}.png"
    if not frame.exists() or n == 0:
        art.render(town.state).save(frame)
    if n:
        write(folder / f"days/{n:04}.md", report(town, n))
        # Older forks may have saved turns from before the English edition.
        for day in range(1, n + 1):
            page = folder / f"days/{day:04}.en.md"
            if day == n or not page.exists():
                write(page, report(town, day, english=True))
    preview = any(item.get("building") for item in town.current["offer"]["options"])
    current = proposals.scene(town)
    if preview or current is not town.state:
        art.render(current, preview=preview).save(folder / "valley.png")
    else:
        (folder / "valley.png").write_bytes(frame.read_bytes())
    write(folder / "README.md", archive(town))
    write(folder / "README.en.md", archive(town, english=True))
    write(town.root / "README.md", home(town))
    write(town.root / "README.en.md", front(town, "en"))
