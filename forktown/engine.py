"""Deterministic village simulation. A saved town is the only input to its next ballot."""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass

SEASONS = ("spring", "summer", "autumn", "winter")
STATS = ("population", "food", "wood", "coins", "joy")
UNITS = ("abitanti cibo legname monete felicità".split(),
         "people food wood coins happiness".split())


def _pair(it, en):
    return {"it": it, "en": en}


def _stats(state):
    return {k: state[k] for k in STATS}


def initial():
    state = dict(turn=0, name="ForkTown", population=10, food=70, wood=33,
                 coins=12, joy=64, buildings=[], season="spring",
                 shortages=0, ruins=False, law=None)
    state["baseline"] = _stats(state)
    return state


@dataclass(frozen=True)
class Action:
    it: str
    en: str
    food: int = 0
    wood: int = 0
    coins: int = 0
    joy: int = 0
    building: str | None = None
    note: tuple[str, str] = ("", "")
    law: str | None = None
    name: str | None = None
    rebuild: bool = False

    def deltas(self, state):
        return dict(population=10 if self.rebuild else 0,
                    food=self.food, wood=self.wood, coins=self.coins,
                    joy=max(-state["joy"], min(self.joy, 100 - state["joy"])))

    def possible(self, s):
        return all(s[k] + v >= 0 for k, v in self.deltas(s).items()) and (
            not self.building or
            (len(s["buildings"]) < 8 and self.building not in s["buildings"]))

    def preview(self, state):
        delta = self.deltas(state)
        lines = []
        for units, note in zip(UNITS, self.note):
            amounts = [f"{delta[k]:+d} {unit}" for k, unit in zip(STATS, units)
                       if delta.get(k) or (k == "joy" and self.joy)]
            lines.append(" · ".join(amounts + ([note] if note else [])))
        return {"label": _pair(self.it, self.en), "effect": _pair(*lines),
                "building": self.building}


WORKS = (
    Action("Orto", "Garden", food=4, wood=-8, building="garden",
           note=("Poi +3 cibo a turno", "Then +3 food per turn")),
    Action("Mercato", "Market", wood=-10, coins=6, building="market",
           note=("Poi +2 monete a turno", "Then +2 coins per turn")),
    Action("Parco", "Park", wood=-4, joy=8, building="park",
           note=("Poi +1 felicità a turno", "Then +1 happiness per turn")),
    Action("Pozzo", "Well", food=10, wood=-6, building="well",
           note=("Protegge dalla siccità", "Protects against drought")),
    Action("Torre di guardia", "Watchtower", food=6, wood=-7, building="watchtower",
           note=("Protegge la legna dai furti", "Guards wood against theft")),
    Action("Granaio", "Granary", food=6, wood=-8, building="granary",
           note=("Salva il raccolto dalle piene", "Saves crops from floods")),
    Action("Mulino", "Mill", wood=-12, building="mill",
           note=("Poi +2 cibo a turno", "Then +2 food per turn")),
    Action("Frutteto", "Orchard", wood=-9, building="orchard",
           note=("Poi +6 cibo a turno in autunno", "Then +6 food per autumn turn")),
    Action("Bottega", "Workshop", wood=-9, coins=-3, building="workshop",
           note=("Poi +2 legname a turno", "Then +2 wood per turn")),
    Action("Locanda", "Inn", wood=-10, building="inn",
           note=("Poi +3 monete se siete almeno 12", "Then +3 coins with 12+ people")),
    Action("Scuola", "School", wood=-14, building="school",
           note=("Raddoppia la crescita", "Doubles population growth")),
    Action("Forno", "Bakery", wood=-6, coins=-5, building="bakery",
           note=("Poi +4 cibo a turno in inverno", "Then +4 food per winter turn")),
)

NAMES = ("Rivafoglia", "Ponteluna", "Valleoca")
FOUND = (
    ("Che nome diamo al borgo?", "What shall we call our village?"),
    ("Ada ha già dipinto la prima insegna. Per ora dice «Qui».",
     "Ada has painted our first sign. For now it says “Here”."),
    [Action(n, n, name=n, note=("Nome sulla mappa", "Town name")) for n in NAMES],
)

OPENING = {
    2: (("Come riempiamo la dispensa?", "How do we fill the pantry?"),
        ("I sentieri sono aperti. Ada consiglia di mettere qualcosa da parte.",
         "The trails are open. Ada wants a little extra in reserve."),
        [Action("Raccogliere castagne", "Gather chestnuts", food=10),
         Action("Seguire il sentiero dei pini", "Walk the pine trail", food=6, wood=4),
         Action("Vendere metà dei funghi", "Sell half the mushrooms", food=6, coins=3)]),
    3: (("La prima opera del borgo", "Our first public work"),
        ("I vicini offrono provviste per il cantiere. Nilo teme un’estate secca.",
         "Neighbours offer supplies for the crew. Nilo fears a dry summer."), WORKS[3:6]),
    4: (("Chi avrà la piazza?", "Who gets the square?"),
        ("Le bancarelle sono rumorose. Le oche, di più.",
         "Traders are loud. Geese are louder."),
        [Action("Affittarla ai mercanti", "Rent it to traders", coins=4, joy=-2),
         Action("Aprire una mensa", "Open a canteen", food=-4, joy=6),
         Action("Accogliere i boscaioli", "Host the loggers", wood=5, joy=-1)]),
    5: (("Una barca dal lago", "A boat from the lake"),
        ("Il battelliere riparte al tramonto. Ada vuole sentire la sua fisarmonica.",
         "The boatman leaves at sunset. Ada wants to hear his accordion."),
        [Action("Ingaggiare il musicista", "Hire the musician", coins=-4, joy=6),
         Action("Comprare trote", "Buy trout", coins=-3, food=12),
         Action("Riparare il molo", "Repair the pier", wood=-2, coins=5)]),
    6: (("La sera delle lanterne", "Lantern night"),
        ("Nilo ha trovato una cassa di vetri colorati.", "Nilo found a crate of coloured glass."),
        [Action("Accendere il falò", "Light the bonfire", wood=-4, joy=6),
         Action("Vendere le lanterne", "Sell the lanterns", wood=-3, coins=6),
         Action("Pescare alla luce delle lampade", "Fish by lamplight", food=9, joy=-2)]),
    7: (("Chi apre la strada al fiume?", "Who clears the way to the river?"),
        ("La piena ha lasciato un prato fertile. La strada serve prima dell’estate.",
         "The flood left fertile ground. We need a road before summer."),
        [Action("Doppio turno per tutti", "Everyone works two shifts", wood=-8, joy=-4),
         Action("Pagare i carpentieri", "Hire carpenters", wood=-6, coins=-4),
         Action("Offrire un pranzo ai volontari", "Feed volunteers", wood=-5, food=-6)]),
    8: (("Che cosa costruiamo sul prato del fiume?", "What shall we build by the river?"),
        ("«Le oche hanno già occupato il prato», dice Ada. A monte si addensano nuvole scure.",
         "“The geese already took the meadow,” says Ada. Dark clouds gather upstream."),
        WORKS[:3]),
}

REBUILD = (
    ("Come ricostruiamo tra le rovine?", "How do we rebuild among the ruins?"),
    ("Restano il giornale e le vecchie mappe. Liberiamo tutti i terreni per ricominciare.",
     "Our paper and old maps survive. All plots will be cleared for a fresh start."),
    [Action("Con i contadini", "With the farmers", food=34, wood=8, joy=24, rebuild=True),
     Action("Con gli artigiani", "With the artisans", food=18, wood=22, joy=22, rebuild=True),
     Action("Con i mercanti", "With the traders", food=20, coins=18, joy=30, rebuild=True)],
)


def _ballot(s):
    t = s["turn"] + 1
    if s["ruins"]:
        return REBUILD
    if s["name"] == "ForkTown":
        return FOUND
    if t in OPENING and all(a.possible(s) for a in OPENING[t][2]):
        return OPENING[t]

    if s["shortages"] or s["food"] < s["population"]:
        need = s["population"]
        return (("Cosa mettiamo in tavola?", "What can we put on the table?"),
                ("Ada raschia il fondo della madia. Tre pasti mancati di fila svuotano il borgo.",
                 "Ada scrapes the flour bin. Three shortages in a row will empty the village."),
                [Action("Organizzare una pesca notturna", "Fish overnight", food=need+4, joy=-4),
                 Action("Barattare assi", "Trade planks", food=2*need, wood=-4)
                 if s["wood"] >= 4 else Action("Cercare radici", "Dig up roots", food=need),
                 Action("Comprare grano", "Buy grain", food=3*need, coins=-5)
                 if s["coins"] >= 5 else Action("Tagliare legna per domani", "Cut wood for tomorrow", wood=8)])

    if t % 7 == 2:
        return (("Quale regola adottiamo?", "Which rule should we adopt?"),
                ("La nuova regola sostituisce la precedente dal prossimo turno.",
                 "The new rule replaces the old one starting next turn."),
                [Action("Legna in comune", "Shared woodlot", wood=2, law="wood",
                        note=("Poi +1 legname a turno", "Then +1 wood per turn")),
                 Action("Orti sui tetti", "Rooftop gardens", food=3, law="food",
                        note=("Poi +2 cibo a turno", "Then +2 food per turn")),
                 Action("Pedaggio al ponte", "Bridge toll", coins=3, joy=-2, law="coins",
                        note=("Poi +1 moneta a turno", "Then +1 coin per turn"))])

    # Work proposals rotate through the remaining affordable sites.
    works = [a for a in WORKS if a.possible(s)]
    if t % 2 == 0 and works:
        start = (t // 2) % len(works)
        choices = (works[start:] + works[:start])[:min(len(works), 2)]
        if len(choices) == 1:
            choices.append(Action("Aprire un sentiero", "Clear a trail", joy=3, food=2))
        return (("È il momento di costruire?", "Is it time to build?"),
                (f"Rimangono {8-len(s['buildings'])} terreni. Nilo indica il prossimo sulla mappa.",
                 f"Plots left: {8-len(s['buildings'])}. Nilo marks the next one on the map."),
                [Action("Tenere libero il terreno", "Keep the plot open", wood=4)] + choices)

    if s["joy"] < 35:
        return (("Il silenzio della piazza", "A silent square"),
                ("Nessuno canta al pozzo. Ada propone una serata insieme.",
                 "Nobody sings at the spring. Ada calls for a night together."),
                [Action("Raccontare leggende", "Tell legends", joy=9),
                 Action("Raccogliere fiori", "Pick flowers", joy=6, food=4),
                 Action("Accogliere i cantastorie", "Host travelling singers", joy=5, coins=3)])

    # Later dilemmas depend on the valley that players have actually built.
    if t % 5 == 0 and s["coins"] >= 12:
        return (("Come investire il tesoro?", "How should we invest our treasury?"),
                ("La cooperativa del porto apre una rotta. Il mercato ottiene prezzi migliori.",
                 "The harbour co-op opens a route. A market secures better prices."),
                [Action("Comprare legname", "Import timber", coins=-6, wood=16),
                 Action("Ordinare farina", "Order flour", coins=-6,
                        food=24 if "market" in s["buildings"] else 16),
                 Action("Finanziare il teatro", "Fund the theatre", coins=-8, joy=12)])
    if t % 4 == 3 and "park" in s["buildings"] and s["food"] >= 3:
        return (("Un nido al centro del parco", "A nest in the park"),
                ("L’oca più anziana cova accanto alla fontana.",
                 "Our oldest goose is nesting beside the fountain."),
                [Action("Deviare il sentiero", "Reroute the path", wood=2, joy=2),
                 Action("Organizzare visite guidate", "Give guided tours", coins=5, joy=-2),
                 Action("Offrire un rifugio", "Provide shelter", joy=7, food=-3)])
    if t % 4 == 1 and s["wood"] >= 8 and t > 14:
        return (("Le travi in eccesso", "Spare timber"),
                ("Nilo disegna una slitta, Ada ci vede già un banco da lavoro.",
                 "Nilo sketches a sled. Ada sees a workbench."),
                [Action("Costruire slitte", "Build sleds", wood=-4, joy=5),
                 Action("Fabbricare mobili", "Make furniture", wood=-6, coins=9),
                 Action("Affumicare pesce", "Smoke fish", wood=-5, food=15)])
    if t % 3 == 0:
        return (("Il giorno di riposo", "A day of rest"),
                ("Nilo ha trovato un violino. Manca solo un violinista.",
                 "Nilo has found a violin. All we need is a violinist."),
                [Action("Costruire strumenti", "Make instruments", wood=2, joy=3),
                 Action("Portare il coro in tournée", "Take the choir on tour", coins=5, joy=-2),
                 Action("Raccogliere bacche", "Pick berries", food=9)])
    return (("Dove mandiamo la carovana?", "Where should the caravan go?"),
            ("La strada del ritorno sarà lunga. Ada prepara i panini.",
             "It is a long trip back. Ada packs sandwiches."),
            [Action("Al bosco dei salici", "To the willow grove", wood=6, joy=-1),
             Action("Al porto", "To the harbour", coins=6, joy=-2),
             Action("Alle fattorie", "To the farms", food=10, joy=-2)])


def _warning(s):
    if s["ruins"]:
        return None
    if s["shortages"]:
        return ("Carenze consecutive", "Consecutive shortages")
    next_turn = s["turn"] + 1
    if next_turn % 28 in (13, 14) and "garden" in s["buildings"]:
        return ("Il fiume minaccia l’orto.", "The river threatens the garden.")
    if next_turn % 28 in (27, 0) and "watchtower" not in s["buildings"]:
        return ("Impronte intorno alla legnaia.", "Footprints around the woodshed.")
    if next_turn % 28 == 21:
        return ("L’inverno ridurrà il raccolto.", "Winter will reduce the harvest.")
    return None


def offer(state):
    title, hint, actions = _ballot(state)
    warning = _warning(state)
    if warning:
        extra = f": {state['shortages']}/3." if state["shortages"] else ""
        hint = [f"{h} {w}{extra}" for h, w in zip(hint, warning)]
    return dict(title=_pair(*title), hint=_pair(*hint),
                options=[a.preview(state) for a in actions])


def _upkeep(s, active, news):
    # Only existing buildings and yesterday's law contribute to today's income.
    sites, season, t = s["buildings"], s["season"], s["turn"]
    food = 0
    if t > 7:
        founders = s.get("founding_population", 10)
        food = founders + max(0, s["population"] - founders) // 2
        if season == "summer" and "well" not in sites:
            food -= 2
        if season == "winter":
            food += 2 if "bakery" in sites else -2
        if season == "autumn":
            food += 8 if "orchard" in sites else 2
    food += 3 * ("garden" in sites) + 2 * ("mill" in sites)
    if s["law"] == "food":
        food += 2
    if active:
        s["coins"] += 2 * ("market" in sites) + (s["law"] == "coins")
        s["coins"] += 3 * ("inn" in sites and s["population"] >= 12)
        s["wood"] += 2 * ("workshop" in sites) + (s["law"] == "wood")
        s["joy"] = min(100, s["joy"] + ("park" in sites))
        if t % 28 == 14 and "garden" in sites:
            if "granary" in sites:
                news.append(("Il granaio salva il raccolto dalla piena.",
                             "The granary saves the harvest from the flood."))
            else:
                lost = min(8, s["food"] + food)
                food -= lost
                news.append((f"La piena porta via {lost} razioni.", f"The flood takes {lost} rations."))
        if t % 28 == 0 and "watchtower" not in sites:
            lost = min(5, s["wood"])
            s["wood"] -= lost
            news.append((f"Le lontre rubano legname per la diga (−{lost}).",
                         f"Otters steal wood for their dam (−{lost})."))

    s["food"] += food - s["population"]
    if s["food"] < 0:
        s["food"] = 0
        s["joy"] = max(0, s["joy"] - 8)
        s["shortages"] += 1
        if s["shortages"] == 3:
            s.update(ruins=True, population=0)
            news.append(("Le famiglie si trasferiscono al campo. Tocca ricostruire.",
                         "The families move to camp. Time to rebuild."))
        else:
            news.append(("Manca il pane. Tre carenze consecutive ci costringeranno a partire.",
                         "Bread ran short. Three shortages in a row will force us to leave."))
    else:
        s["shortages"] = 0
        if active and t > 14 and t % 7 == 0 and s["joy"] >= 65 and s["food"] >= 3*s["population"]:
            growth = 2 if "school" in sites else 1
            s["population"] += growth
            news.append((f"Nuovi arrivi al villaggio (+{growth}).", f"New arrivals in town (+{growth})."))


# Opening headlines match the three reactions in OPENING. The choice itself
# and the before/after indicators are printed separately by the newspaper.
GAZETTE = {
    2: [
        ("Dieci razioni sotto i ricci", "Ten rations under the chestnut shells"),
        ("La resinosa via dei pini", "The sticky pine trail"),
        ("I funghi pagano il viaggio", "Mushrooms pay for the trip"),
    ],
    3: [
        ("Acqua fresca dalla prima falda", "Fresh water from the new well"),
        ("Una sentinella sopra i tetti", "A lookout above the rooftops"),
        ("Il grano sale al piano di sopra", "Our grain moves upstairs"),
    ],
    4: [
        ("Le bancarelle sfrattano le oche", "Stalls displace the geese"),
        ("Un posto a tavola per tutti", "A seat for everyone"),
        ("La piazza profuma di abete", "Fir scent fills the square"),
    ],
    5: [
        ("Il valzer del battelliere", "The boatman’s waltz"),
        ("Dodici porzioni di trota", "Twelve servings of trout"),
        ("Il molo riapre al tramonto", "The pier reopens at sunset"),
    ],
    6: [
        ("Un secondo sole in paese", "A second sun in the village"),
        ("Il lago compra le nostre luci", "The lake buys our lights"),
        ("Reti piene al chiaro di luna", "Full nets in the moonlight"),
    ],
    7: [
        ("Il primo carro attraversa il guado", "First cart across the ford"),
        ("La strada porta la firma dei carpentieri", "Carpenters make their mark"),
        ("Una strada per un pranzo", "A road for a meal"),
    ],
    8: [
        ("L’orto conquista il prato", "The garden wins the meadow"),
        ("Le bancarelle arrivano al fiume", "Market stalls reach the river"),
        ("Il parco delle oche apre i cancelli", "Goose Park opens its gates"),
    ],
}

DISPATCHES = {
    2: ("Ada appende le provviste al soffitto. «L’unico punto dove le oche non arrivano».",
        "Ada hangs the supplies from the ceiling. “The only spot the geese can’t reach.”"),
    3: ("Nilo appende al muro del nuovo edificio una targa con i nomi dei primi dieci abitanti.",
        "Nilo hangs a plaque with the first ten villagers’ names on the new building."),
    4: ("Nilo sposta la panchina per fare spazio. Gli anziani si portano dietro la scacchiera.",
        "Nilo moves the bench to make room. The elders take their chessboard along."),
    5: ("Ada saluta dalla riva. La barca scompare tra i canneti prima che faccia buio.",
        "Ada waves from the shore. The boat slips into the reeds before dark."),
    6: ("Dall’altra parte del lago una lanterna risponde ai segnali di Nilo.",
        "A lantern on the opposite shore answers Nilo’s signals."),
    7: ("Dalla strada nuova si scorge un prato sul fiume. Ada ci vede già le sue zucchine.",
        "The new road reveals a meadow by the river. Ada can already picture her courgettes."),
}

MEADOW_NEWS = (
    ("Ada mette da parte quattro razioni. Il fiume lambisce il primo gradino del ponte.",
     "Ada sets four rations aside. Water laps at the first step of the bridge."),
    ("Nilo incassa sei monete dai mercanti. Le oche occupano il banco del pesce.",
     "Nilo collects six coins from the traders. The geese take over the fish stall."),
    ("Ada collauda la prima panchina. Gli abitanti votano per lasciare alle oche la seconda.",
     "Ada tests the first bench. The villagers leave the second one to the geese."),
)


def advance(state, choice):
    if choice is not None and (type(choice) is not int or choice not in (0, 1, 2)):
        raise ValueError("Scelta non valida / Invalid choice")
    s = deepcopy(state)
    s["turn"] += 1
    s["season"] = SEASONS[((s["turn"] - 1) // 7) % 4]
    news = []
    if choice is None:
        title = ("Un giorno di quiete", "A quiet day")
        news.append(("Nessun voto. Ada sorveglia la dispensa.",
                     "No votes. Ada keeps watch over the pantry."))
        if not s["ruins"]:
            _upkeep(s, False, news)
    else:
        action = _ballot(state)[2][choice]
        title = action.it, action.en
        if action.name:
            s["name"] = action.name
            news.append((f"Ada ridipinge l’insegna. Benvenuti a {s['name']}!",
                         f"Ada repaints the sign. Welcome to {s['name']}!"))
        elif action.rebuild:
            s.update(buildings=[], shortages=0, ruins=False, law=None)
            s.pop("founding_population", None)
            news.append(("Dieci abitanti tornano al borgo con nuove provviste.",
                         "Ten villagers return with fresh supplies."))
        elif s["turn"] in GAZETTE and action in OPENING[s["turn"]][2]:
            title = GAZETTE[s["turn"]][choice]
            news.append(MEADOW_NEWS[choice] if s["turn"] == 8 else DISPATCHES[s["turn"]])
        elif action.building:
            news.append((f"Nilo inaugura la nuova opera sul terreno {len(s['buildings'])+1}.",
                         f"Nilo opens the new building on plot {len(s['buildings'])+1}."))
        elif action.law:
            news.append(("Ada appende la nuova regola alla porta del municipio.",
                         "Ada pins the new rule to the town hall door."))
        else:
            if action.food > 0:
                news.append(("Per oggi Ada può rimettere via la bilancia. C’è qualcosa in più per tutti.",
                             "Ada puts the scales away for today. There is a little extra for everyone."))
            elif action.coins > 0:
                news.append(("Nilo conta le monete e annota l’incasso sul retro della mappa.",
                             "Nilo counts the coins and records today’s earnings on the back of the map."))
            elif action.wood > 0:
                news.append(("Nilo mette le nuove assi al riparo sotto la tettoia.",
                             "Nilo stacks the new planks under cover."))
            else:
                news.append(("Ada ritrova il sorriso. Anche il vecchio mugnaio si ferma a festeggiare.",
                             "Ada is smiling again. Even the old miller joins the celebrations."))
        for k, delta in action.deltas(state).items():
            s[k] += delta
        if not action.rebuild:
            _upkeep(s, True, news)
        if action.building:
            s["buildings"].append(action.building)
        if action.law:
            s["law"] = action.law
    if s["turn"] % 30 == 0:
        delta = [s[key] - s["baseline"][key] for key in STATS]
        news.append(tuple(label + " · ".join(f"{unit} {v:+d}" for unit, v in zip(units, delta))
                          for label, units in zip(("Bilancio di 30 turni: ", "30-turn review: "), UNITS)))
        s["baseline"] = _stats(s)
    return s, dict(title=_pair(*title), body=_pair(*(" ".join(line[i] for line in news) for i in range(2))))
