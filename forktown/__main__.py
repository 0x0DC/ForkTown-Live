"""Run a private rehearsal or play a local valley without a GitHub token."""
from __future__ import annotations

import argparse
from pathlib import Path
from shutil import copy2

from . import foundation, proposals
from .press import MARKS, display, options, publish
from .town import Town, write

READMES = {"it": "README.md", "en": "README.en.md"}


def play(town, scores):
    town.resolve(town.state["turn"] + 1, scores)
    publish(town)


def demo(folder, lang="it"):
    folder = Path(folder)
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        raise ValueError(f"{folder} · Scegli una cartella vuota." if lang == "it"
                         else f"{folder} · Choose an empty directory.")
    original = Town.create(folder / "orto", "orto")
    publish(original)
    for _ in range(7):
        play(original, [5, 2, 1])
    other = original.fork_to(folder / "mercato", 7, "mercato")
    publish(other)
    if original.state != other.state:
        raise ValueError("The two timelines do not share the same starting point")
    play(original, [9, 6, 3])
    play(other, [6, 9, 3])
    for _ in range(6):
        play(original, [3, 1, 0])
        play(other, [3, 1, 0])
    for town, expected in ((original, [34, 12]), (other, [20, 30])):
        if [town.state["food"], town.state["coins"]] != expected:
            raise ValueError("Unexpected totals on turn 14")
        print(town.root / READMES[lang], display(town.state, lang))
    return original, other


def exhibit(towns, out):
    out.mkdir(exist_ok=True, parents=True)
    s = towns[0].day(7)["state"]
    text = ["# Il prato sul fiume · The riverside meadow",
            "← ForkTown · [Italiano](../../README.md) · [English](../../README.en.md)",
            "Prova accelerata con voti simulati · Accelerated replay with simulated votes",
            "## 07 · La strada al fiume / A route to the river", display(s, "it"), display(s, "en"),
            "![Valle / Valley](07.png)"]
    copy2(towns[0].folder / "days/0007.png", out / "07.png")
    offer = towns[0].day(7)["offer"]
    for lang in ("it", "en"):
        text += ["**" + offer["title"][lang] + "**", options(offer, lang)]
    for town, title in zip(towns, ["Orto / Garden", "Mercato / Market"]):
        day = town.day(8)
        route = town.meta["repo"] + ".png"
        copy2(town.folder / "days/0008.png", out / route)
        text += ["## 08 · " + title, f"![{title}]({route})",
                 " · ".join(f"{e} {n}" for e, n in zip(MARKS, day["ballot"]["counts"])),
                 display(day["state"], "it", s), display(day["state"], "en", s),
                 day["story"]["body"]["it"], day["story"]["body"]["en"]]
    text += ["## 14 · Dopo la piena / After the flood",
             "L’orto perde 8 razioni nella piena. Le bancarelle hanno fruttato due monete al giorno. "
             "Il terreno è lo stesso, i raccolti e il tesoro no.",
             "The flood takes 8 rations from the garden. The stalls have earned two coins a day. "
             "The same plot has yielded different harvests and different fortunes.",
             "| Ramo / Timeline | Cibo / Food | Monete / Coins |\n|---|---:|---:|\n" +
             "\n".join(f"| {name} | {t.state['food']} | {t.state['coins']} |"
                        for name, t in zip(["Orto / Garden","Mercato / Market"], towns)),
             "[Ripeti la prova / Replay locally](../play.md)"]
    write(out / "README.md", "\n\n".join(text))
    english = [
        "# The riverside meadow", "[Play in English](../../README.en.md) · [Italiano](README.md)",
        "Two simulated towns share the same first seven turns. Follow what happens when they vote differently on turn eight.",
        "## Turn 7 · A route to the river", display(s, "en"), "![The meadow next to the river](07.png)",
        "**" + offer["title"]["en"] + "**", options(offer, "en"),
    ]
    for town, name in zip(towns, ("Garden", "Market")):
        day = town.day(8)
        english += [f"## Turn 8 · {name}", f"![{name} in the meadow]({town.meta['repo']}.png)",
                    " · ".join(f"{e} {n}" for e, n in zip(MARKS, day["ballot"]["counts"])),
                    display(day["state"], "en", s), day["story"]["body"]["en"]]
    english += ["## Turn 14 · After the flood",
                "The flood takes eight rations from the garden. The stalls have earned two coins a day.",
                "| Timeline | Food | Coins |\n|---|---:|---:|\n" +
                "\n".join(f"| {name} | {t.state['food']} | {t.state['coins']} |"
                          for name, t in zip(("Garden", "Market"), towns)),
                "To replay both outcomes, run `python -m forktown --lang en demo` after [setup](../play.md#english)."]
    write(out / "README.en.md", "\n\n".join(english))


def show(town, lang):
    it = lang == "it"
    print(town.state["name"], "·", "Turno" if it else "Turn", town.state["turn"])
    print(display(town.state, lang))
    if town.founding:
        phase = town.meta["foundation"]
        roles = town.state.get("roles", [])
        print(f"{phase['players']}/{foundation.MIN_PLAYERS}",
              "giocatori reali iscritti" if it else "real players registered")
        print(f"{len(roles)}/{len(foundation.JOBS)}", "mestieri coperti" if it else "trades filled")
        present, pending = ("Presente", "In arrivo") if it else ("Here", "Expected")
        for job, labels in foundation.JOBS.items():
            print(labels[0 if it else 2], "·", present if job in roles else pending)
        if phase["register"]:
            print("🎉", "Iscriviti al borgo" if it else "Join the village", phase["register"]["url"])
            print("Premi 🎉 sotto il primo messaggio o sceglila dal menu della faccina. I commenti non contano."
                  if it else "React with 🎉 under the opening post using the button or smiley menu. Comments do not count.")
    else:
        if town.state["turn"]:
            story = town.current["story"]
            print("La voce del borgo" if it else "The Valley Post", "·", story["title"][lang])
            print(story["body"][lang])
        offer = town.current["offer"]
        print(offer["title"][lang])
        print(offer["hint"][lang])
        print(options(offer, lang))
        if town.meta["poll"]:
            print("Vota su GitHub" if it else "Vote on GitHub", town.meta["poll"]["url"])
    for line in proposals.plaque(town, lang):
        print(line)
    if "/" in town.meta["repo"]:
        print(proposals.links(town.meta["repo"], lang))
    print(town.root / READMES[lang])


def main(argv=None):
    # A missing subcommand flag must not overwrite --lang set before the command.
    language = argparse.ArgumentParser(add_help=False)
    language.add_argument("--lang", choices=READMES, default=argparse.SUPPRESS,
                          help="lingua di gioco / game language (default: it)")
    parser = argparse.ArgumentParser(prog="python -m forktown", parents=[language])
    commands = parser.add_subparsers(dest="action", required=True)
    trial = commands.add_parser("demo", parents=[language], help="seven days, two forks, seven more days")
    trial.add_argument("path", nargs="?", type=Path, default=Path(".demo"))
    trial.add_argument("--exhibit", action="store_true", help="refresh docs/demo")
    for command in ["new", "show", "vote", "fork"]:
        p = commands.add_parser(command, parents=[language])
        p.add_argument("path", type=Path)
        if command == "vote":
            p.add_argument("turn", type=int)
            p.add_argument("totals", nargs=3, type=int, help="counts for +1, heart, rocket")
        if command == "fork":
            p.add_argument("turn", type=int)
            p.add_argument("destination", type=Path)
    args = parser.parse_args(argv)
    lang = getattr(args, "lang", "it")
    if args.action in ("new", "fork"):
        dest = args.destination if args.action == "fork" else args.path
        if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
            parser.error("Scegli una cartella vuota." if lang == "it" else "Choose an empty directory.")
    if args.action == "demo":
        try:
            towns = demo(args.path, lang)
        except ValueError as exc:
            parser.error(str(exc))
        if args.exhibit:
            exhibit(towns, Path("docs/demo"))
        return
    if args.action == "new":
        town = Town.create(args.path)
        publish(town)
    else:
        town = Town(args.path)
        if args.action == "vote":
            if "/" in town.meta["repo"]:
                parser.error("Per simulare voti crea prima un fork locale in una nuova cartella."
                             if lang == "it" else "Never simulate votes in a GitHub town. Fork it to a new directory.")
            town.resolve(args.turn, args.totals)
            publish(town)
        if args.action == "fork":
            town = town.fork_to(args.destination, args.turn, args.destination.name)
            publish(town)
    show(town, lang)


if __name__ == "__main__":
    main()
