# Contribuire · Contribute

## Italiano

[Proponi un’idea](https://github.com/0x0DC/ForkTown-Live/issues/new?template=proposta.yml) · [Bacheca](https://github.com/0x0DC/ForkTown-Live/issues?q=is%3Aissue%20label%3Aproposal)

Questi link portano alla partita pubblica. Per un fork usa il README del tuo borgo.
Puoi partecipare già durante la fondazione. Bastano un titolo e una descrizione in italiano
dell’idea, dei suoi effetti e del momento in cui dovrebbe entrare in gioco. Ometti dati
personali e identificativi. La [proposta](docs/play.md#proposte-dei-cittadini) compare
subito in Bacheca con l’etichetta `proposal`. Usa i commenti per discuterne e 👍 sul primo
messaggio per sostenerla. Il sostegno è informale, senza soglie automatiche né effetti
sull’iscrizione o sul voto. I manutentori assegnano `accepted` alle idee accolte.

**Per realizzare un’idea**, apri una pull request con un caso di gioco riproducibile,
testi in italiano e inglese e, per la mappa, immagini prima e dopo. Lascia intatti i
salvataggi e i README generati. I manutentori esaminano e provano la modifica prima di
integrarla. Il gioco non esegue il testo delle Issue.

## English

[Suggest an idea](https://github.com/0x0DC/ForkTown-Live/issues/new?template=proposal.yml) · [Noticeboard](https://github.com/0x0DC/ForkTown-Live/issues?q=is%3Aissue%20label%3Aproposal)

These links lead to the public game. For a fork, use your village’s README.
You can take part even while the village is being founded. Pick a title and describe your
idea, its effects and timing in English. Leave out personal details and identifiers.
Your [proposal](docs/play.md#citizen-proposals) appears immediately on the Noticeboard
with the `proposal` label. Discuss it in the comments and use 👍 on the opening post to
show informal support. There is no automatic threshold and your sign-up and vote stay
unchanged. Maintainers mark ideas they accept with `accepted`.

**To implement an idea**, open a pull request with a reproducible scenario, Italian and
English copy, and before and after screenshots for map changes. Leave generated saves
and README files untouched. Maintainers review and test each change before merging it.
The game never runs issue text as code.

## Sviluppo · Development

[Licenze / Licences](CREDITS.md) · [Partita locale / Local game](docs/play.md#partita-locale--local-game)

- `forktown/engine.py` · simulazione e storia / simulation and story
- `forktown/art.py` · grafica originale / original pixel art
- `forktown/town.py` · voti, salvataggi e bivi / ballots, saves and branching
- `forktown/proposals.py` · bacheca ed eventi approvati / noticeboard and reviewed events
- `forktown/press.py` · giornale, mappa e riepiloghi / newspaper, map and weekly reports
- `forktown/github.py` · automazione e recupero / bot, polling and recovery

Dopo l’installazione esegui `python -m unittest discover -v` e `python -m forktown demo .demo/review`
con una cartella di destinazione vuota. Modifica le opzioni di voto solo tra due turni.
Quando aggiorni un fork, importa codice e grafica lasciando fuori `town/` e i README generati
dal borgo di origine. Escludi dai commit token, elenchi di reazioni e identificativi degli utenti.

Run `python -m unittest discover -v` and `python -m forktown demo .demo/review` in a fresh directory
after [setup](docs/play.md). Only change a live offer between rounds. When updating a fork,
bring in code and assets independently of the parent’s `town/` and generated README files.
Never check in tokens, raw reaction lists or user identifiers.

### Mappa interattiva / Interactive map

La pagina usa solo il salvataggio pubblico e le sue modifiche su Git, senza API dal browser
o dati dei profili. Il flusso **ForkTown map** pubblica su Pages dopo un cambio del codice
o del borgo. I controlli delle iscrizioni a totale invariato lasciano la pagina com’è.

The page reads a static snapshot of the public village and its recent Git history.
No profiles or tokens are sent to the browser. The **ForkTown map** workflow updates
Pages when code or game data changes. An unchanged headcount causes no new deployment.

Da un clone completo di ForkTown-Live, con una cartella di uscita vuota /
From a full ForkTown-Live clone with an empty output directory:

```sh
python -m forktown.web .demo/map
python -m http.server 8000 --bind 127.0.0.1 --directory .demo/map
```

Test facoltativi da un secondo terminale, con Playwright, Chrome e WebKit installati /
Optional tests in another terminal with Playwright, Chrome and WebKit installed:

```sh
node tests/map.cjs
```
