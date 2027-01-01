# ForkTown · Come nasce una città

**Beta pubblica v0.5.0** · [English](design.en.md) · [Gioca su ForkTown-Live](https://github.com/0x0DC/ForkTown-Live) · [Regole in italiano e inglese](play.md) · [Contribuisci](../CONTRIBUTING.md)

Sull’ultimo prato vicino al fiume c’è posto per un orto, un mercato o un parco.
La comunità sceglie una sola opera. Chi si chiede «E se avessimo scelto il mercato?»
può ripartire dallo stesso giorno con un fork e vedere dove porta l’altra scelta.

## Una luce sul ponte

Sulla [mappa interattiva del borgo pubblico](https://0x0dc.github.io/ForkTown-Live/)
Ada accoglie chiunque passi sul ponte. Durante la fondazione ogni iscritto accende una
lanterna senza nome, fino a dieci. Dall’undicesimo si aggiunge una corona di stelle.
Il conteggio è previsto ogni mezz’ora circa e può subire ritardi. La luce cambia con l’ora
di Roma. Esplorare le case, la bacheca, il campanile o gli animali lascia intatta la partita.

## Prima di dare un nome al borgo

Nel [README](../README.md) apri **Iscriviti al borgo**. Sotto il primo messaggio premi
🎉 oppure scegli 🎉 dal menu della faccina. Scrivere l’emoji in un commento non vale come iscrizione.
Le reazioni sono pubbliche. Il gioco conserva il totale degli account personali
distinti. Puoi togliere la reazione per ritirarti prima che si apra la prima votazione.

All’inizio nella valle vivono dieci abitanti simulati. Ogni sera ne arriva uno con sette
razioni e un mestiere. Prima il contadino, poi il falegname, il costruttore, l’esploratore
e il medico. Al quinto arrivo il borgo conta quindici abitanti. Durante l’attesa il turno
resta a zero e nessuno consuma le riserve.

Il primo controllo serale con **almeno dieci giocatori iscritti e tutti e cinque i mestieri**
apre il voto sul nome. Da quel momento chiunque abbia un account GitHub personale può votare.
L’iscrizione iniziale e il voto sul nome si svolgono in due Issue diverse.

## Un seme per il 2027

Il fondatore ha aperto la prima [proposta dei cittadini](play.md#proposte-dei-cittadini)
il 1° gennaio 2027, [Un seme per il 2027](https://github.com/0x0DC/ForkTown-Live/issues/2).
Un seme simbolico sulla mappa racconta la crescita del borgo. Quando arriva l’esploratore,
spunta un germoglio. Con il medico diventa un alberello. L’albero diventa adulto alla
fondazione del borgo, quando si apre il voto sul nome.

La prima fioritura avviene al primo aggiornamento dal **1° gennaio 2028** in cui l’albero
è adulto. Fa fede l’ora di Roma (`Europe/Rome`). La crescita e la fioritura non consumano
risorse né voti.

## Una sera nella valle

I controlli serali iniziano alle **21:00, ora di Roma**. Durante la fondazione o la pausa si può
recuperare la sera precedente fino alle **06:00 escluse**. Ripetere il controllo per la stessa
sera non porta un secondo abitante. Le giornate perse non vengono simulate in blocco.

Ogni nuova votazione pubblica dura almeno **18 ore**. La scadenza prevista è la prima
occorrenza delle 21:00 che lascia ai giocatori tutto quel tempo. Se una votazione si apre
il 29 dicembre alle 03:06, le 21:00 dello stesso giorno distano solo 17 ore e 54 minuti.
Si voterà quindi fino alle 21:00 del 30 dicembre, salvo ritardi nello scrutinio.

Il giornale riporta l’ora effettiva del conteggio. Dopo i tentativi notturni,
**Actions → Village health** verifica l’avanzamento e segnala eventuali ritardi con un’esecuzione fallita.
La [guida operativa](play.md) spiega come riprendere.

## Le scelte di progetto

Questa tabella raccoglie le regole della beta e distingue gli sviluppi futuri.
I numeri permettono di indicare una regola precisa quando si propone una modifica.

### Identità e simulazione

| N. | Tema | Regola o obiettivo |
| --- | --- | --- |
| 01 | Nome | Il gioco si chiama ForkTown. La comunità vota il nome del borgo. |
| 02 | Motivazione | Un voto di oggi deve lasciare una traccia visibile nei giorni successivi. |
| 03 | Accessibilità | Anche chi usa poco GitHub dovrebbe riuscire a votare in un minuto. |
| 04 | Tono | La valle è accogliente, con qualche imprevisto assurdo e oche invadenti. |
| 05 | Lingue | Italiano e inglese condividono la stessa votazione e lo stesso risultato. |
| 06 | Durata | Il borgo continua nel tempo. Ogni trenta turni si fa il bilancio. |
| 07 | Fondazione | Le iscrizioni dei giocatori e i mestieri degli abitanti sono due requisiti distinti. |
| 08 | Indicatori | Popolazione, cibo, legname, tesoro e felicità guidano le scelte. |
| 09 | Responsabilità | La comunità decide opere, leggi e risposte alle crisi. La simulazione gestisce le attività ordinarie. |
| 10 | Costruzioni | La mappa evidenzia il terreno proposto prima della votazione. |
| 11 | Evoluzione | Le opere e le leggi cambiano le possibilità future del borgo. |
| 12 | Rovina | Dopo tre carenze di cibo consecutive si vota la ricostruzione. La cronaca resta consultabile. |

### Dal voto al giornale

| N. | Tema | Regola o obiettivo |
| --- | --- | --- |
| 13 | Calendario | Si punta a un voto al giorno, rispettando la durata minima e la chiusura effettiva. |
| 14 | Diritto di voto | Un voto per account personale. I bot sono esclusi. |
| 15 | Scheda | Si può cambiare reazione fino allo scrutinio. Lasciare due o tre scelte annulla la scheda. |
| 16 | Alternative | Ogni giorno la città propone tre scelte legate alla situazione del borgo. |
| 17 | Pareggio | Si sorteggia soltanto tra le opzioni in testa. Il giornale permette di verificare il risultato. |
| 18 | Inattività | Il borgo copre i bisogni essenziali. Dopo sette turni senza voti validi si ferma fino al prossimo voto valido. |
| 19 | Informazioni | Costi e benefici immediati sono visibili prima di votare. I rischi futuri si possono intuire dagli indizi. |
| 20 | Imprevisti | Gli eventi dipendono anche dalle scelte passate. I segnali aiutano a prevedere una crisi. |
| 21 | Giornale | Ada e Nilo raccontano l’esito. Gli indicatori mostrano le differenze rispetto al giorno precedente. |
| 22 | Riconoscimenti | I titoli facoltativi di Fondatore e Cartografo lasciano invariato il peso del voto. |
| 23 | Sindaco | Idea futura. Un sindaco eletto potrebbe proporre un’opera, senza diritto di veto. |
| 24 | Contestazioni | I moderatori motivano pubblicamente ogni annullamento e indicono una nuova votazione. |

### Mappa, archivio e città parallele

| N. | Tema | Regola o obiettivo |
| --- | --- | --- |
| 25 | Accesso | Chiunque può esplorare la mappa pubblica. Iscrizioni, proposte e votazioni si svolgono nelle Issue di GitHub. |
| 26 | Stile | La mappa in pixel art cambia colore con le stagioni. |
| 27 | Territorio | La valle offre otto terreni per dodici opere possibili. |
| 28 | Telefono | Il dilemma, la spiegazione e il collegamento al voto precedono la mappa. |
| 29 | Archivio | Ogni turno conserva mappa, racconto, voti aggregati e variazioni degli indicatori. |
| 30 | Settimana | Ogni sette turni l’archivio riassume i cambiamenti del borgo. |
| 31 | Primo fork | Una nuova comunità può attivare la propria città seguendo la procedura guidata. |
| 32 | Bivio | Si parte da un turno salvato, anche precedente all’ultima decisione. |
| 33 | Eredità | Mappa, risorse e cronaca seguono il borgo fino al bivio. Al turno zero restano i mestieri e si raccolgono nuove iscrizioni. |
| 34 | Autonomia | Ciascuna città conserva i propri salvataggi e sceglie quali aggiornamenti adottare. |
| 35 | Confronto | Idea futura. Un albero pubblico facoltativo potrebbe confrontare le città a parità di turni dal bivio. |
| 36 | Relazioni | Per il futuro sono previsti commercio e diplomazia facoltativi. Le guerre sono escluse. |

### Beta e contributi

| N. | Tema | Regola o obiettivo |
| --- | --- | --- |
| 37 | Partita pubblica | La comunità si ritrova su [0x0DC/ForkTown-Live](https://github.com/0x0DC/ForkTown-Live). |
| 38 | Server e costi | GitHub Actions gestisce la beta. L’eventuale server dedicato e il budget restano da valutare. |
| 39 | Licenze | [MIT](../LICENSE) per il codice e [CC BY 4.0](../CREDITS.md) per grafica e testi originali. |
| 40 | Contributi | Chiunque può proporre una modifica. I responsabili la esaminano e la provano prima di integrarla. |
| 41 | Verifica | La demo locale simula sette turni e confronta due città nate dallo stesso bivio. |
| 42 | Documentazione | Questa pagina raccoglie le scelte di progetto. Le [regole](play.md) spiegano come giocare e gestire un fork. |

## Due storie dello stesso prato

Nella [demo locale](demo/README.md) il voto è simulato e si parte direttamente dalla
scelta del nome, senza la fase di iscrizione. Al termine del settimo turno il borgo ha
20 razioni, 15 unità di legname e 12 monete. Il giorno dopo si decide che cosa costruire.

> «Le oche hanno già occupato il prato», dice Ada, la fornaia. «Qualcuno le avverta che oggi si vota.»

| Reazione | Opera | Legname richiesto | Beneficio immediato |
| --- | --- | ---: | --- |
| 👍 | Orto | 8 | 4 razioni |
| ❤️ | Mercato | 10 | 6 monete |
| 🚀 | Parco | 4 | 8 punti felicità |

Nella prima città l’orto vince con 9 voti contro 6 per il mercato e 3 per il parco.
Nella seconda, nata dal salvataggio del turno 7, prevale il mercato. Sei raccolti e una piena
più tardi, il giornale racconta due storie diverse.

| Borgo | Cibo al turno 8 | Monete al turno 8 | Cibo al turno 14 | Monete al turno 14 |
| --- | ---: | ---: | ---: | ---: |
| Orto | 24 | 12 | 34 | 12 |
| Mercato | 20 | 18 | 20 | 30 |

> «Le oche», precisa Ada, «sono rimaste in entrambe le città.»

Hai un’idea per il prato? [Proponila in italiano](play.md#proposte-dei-cittadini)
o partecipa alla discussione in Bacheca. Se vuoi anche realizzarla,
segui la [guida per contribuire al codice](../CONTRIBUTING.md).
