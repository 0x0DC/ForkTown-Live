# Contribuire · Contribute

Per proporre una modifica apri una pull request con un caso di gioco riproducibile, testi in italiano
e inglese e, per la mappa, una schermata prima e dopo. Lascia intatti i salvataggi e i README
generati. Un responsabile esamina ogni proposta e ne prova gli effetti prima dell’unione.

Open a pull request with a reproducible scenario, Italian and English copy, and before/after
screenshots for map changes. Leave generated saves and README files untouched. A maintainer
reviews and tests each contribution. See [licenses](CREDITS.md).

- `forktown/engine.py` · pure state transitions and story
- `forktown/art.py` · original pixel art
- `forktown/town.py` · ballots, saves and timeline branching
- `forktown/press.py` · newspaper, map, README and weekly reports
- `forktown/github.py` · bot, polling and recovery

Run `python -m unittest discover -v` and `python -m forktown demo .demo/review` in a fresh directory
after [setup](docs/play.md). Only change a live offer between rounds. When updating a fork,
bring in code and assets independently of the parent’s `town/` and generated README files.
Never check in tokens, raw reaction lists or user identifiers.
