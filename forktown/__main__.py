"""Run a private rehearsal or play a local valley without a GitHub token."""
from __future__ import annotations

import argparse
from pathlib import Path
from shutil import copy2

from .press import MARKS, display, options, publish
from .town import Town, write


def play(town, scores):
    town.resolve(town.state["turn"] + 1, scores)
    publish(town)


def demo(folder):
    folder = Path(folder)
    if folder.exists() and any(folder.iterdir()):
        raise ValueError(f"{folder} is not empty. Choose another directory.")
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
        print(town.root, display(town.state, "it"))
    return original, other


def exhibit(towns, out):
    out.mkdir(exist_ok=True, parents=True)
    s = towns[0].day(7)["state"]
    text = ["# Il prato sul fiume · The riverside meadow",
            "[← ForkTown](../../README.md)",
            "Prova accelerata con voti simulati · Accelerated replay with simulated votes",
            "## 07 · La strada al fiume / A route to the river", display(s, "it"), display(s, "en"),
            "![Valle / Valley](07.png)"]
    copy2(towns[0].folder / "days/0007.png", out / "07.png")
    for lang in ("it", "en"):
        offer = towns[0].day(7)["offer"]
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
             "The flood takes 8 rations from the garden. The stalls have earned two coins a day.",
             "| Ramo / Timeline | Cibo / Food | Monete / Coins |\n|---|---:|---:|\n" +
             "\n".join(f"| {name} | {t.state['food']} | {t.state['coins']} |"
                        for name, t in zip(["Orto / Garden","Mercato / Market"], towns)),
             "[Ripeti la prova / Replay locally](../play.md)"]
    write(out / "README.md", "\n\n".join(text))


def main():
    parser = argparse.ArgumentParser(prog="python -m forktown")
    commands = parser.add_subparsers(dest="action", required=True)
    trial = commands.add_parser("demo", help="seven days, two forks, seven more days")
    trial.add_argument("path", nargs="?", type=Path, default=Path(".demo"))
    trial.add_argument("--exhibit", action="store_true", help="refresh docs/demo")
    for command in ["new", "show", "vote", "fork"]:
        p = commands.add_parser(command)
        p.add_argument("path", type=Path)
        if command == "vote":
            p.add_argument("turn", type=int)
            p.add_argument("totals", nargs=3, type=int, help="counts for +1, heart, rocket")
        if command == "fork":
            p.add_argument("turn", type=int)
            p.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.action == "demo":
        towns = demo(args.path)
        if args.exhibit:
            exhibit(towns, Path("docs/demo"))
        return
    if args.action == "new":
        if args.path.exists() and any(args.path.iterdir()):
            parser.error("Choose an empty directory")
        town = Town.create(args.path)
        publish(town)
    else:
        town = Town(args.path)
        if args.action == "vote":
            if "/" in town.meta["repo"]:
                parser.error("Never simulate votes in a GitHub town. Fork it to a new directory.")
            town.resolve(args.turn, args.totals)
            publish(town)
        if args.action == "fork":
            if args.destination.exists() and any(args.destination.iterdir()):
                parser.error("Choose an empty directory")
            town = town.fork_to(args.destination, args.turn, args.destination.name)
            publish(town)
    print(town.state["name"], town.state["turn"], display(town.state, "it"))
    print(town.current["offer"]["title"]["it"])
    print(options(town.current["offer"], "it"))
    print(town.root / "README.md")


if __name__ == "__main__":
    main()
