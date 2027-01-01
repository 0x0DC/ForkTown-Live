import {createValley} from './valley.js';

const $ = id => document.getElementById(id);
const lang = new URLSearchParams(location.search).get('lang') === 'en' ? 'en' : 'it';
const t = (it, en) => lang === 'it' ? it : en;
const locale = t('it-IT','en-GB');
const repo = 'https://github.com/0x0DC/ForkTown-Live';
const issue = n => `${repo}/issues/${n}`;
const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
let motion = !motionPreference.matches, mode = 'auto', data, place = 'valley';
let scene = createValley(document.querySelector('canvas'));
const esc = value => String(value).replace(/[&<>"']/g, c =>
  ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
const str = pair => esc(pair[lang]);
const fmt = (date, options) => new Date(date).toLocaleString(locale, {timeZone:'Europe/Rome', ...options});
const day = date => fmt(date, {day:'numeric', month:'short'});
const stamp = date => fmt(date, {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'});
const rome = new Intl.DateTimeFormat('it-IT',{timeZone:'Europe/Rome',hour:'2-digit',minute:'2-digit',hourCycle:'h23'});

document.documentElement.lang = lang;
document.title = 'ForkTown · ' + t('La valle','The valley');
document.querySelectorAll('[data-it]').forEach(n => n.textContent = n.dataset[lang]);
$(lang).setAttribute('aria-current','page');
$('rules').href = `${repo}/blob/main/docs/play.md#${t('italiano','english')}`;
$('archive').href = `${repo}/blob/main/town/README${t('','.en')}.md`;
const label = (el, text) => { el.title = text; el.setAttribute('aria-label', text); };
label($('lighting'),t('Luce nella valle','Valley lighting'));
label($('where'),t('Esplora un luogo','Explore a place'));
label($('labels'),t('Etichette sulla mappa','Map labels'));
$('labels').setAttribute('aria-pressed','true');

// Hand-drawn icons on the same tiny grid as the valley.
const art = {
  players: ['...KKK...','..KYYYK..','..KYWYK..','.KRRRRRK.','KKKKKKKKK','.KYWWWYK.','.KYYWYYK.','.KOYYYOK.','..KKKKK..','...KYK...','....K....'],
  population: ['...KKKK....','..KRRRRK...','.KROORRRK..','.KKKKKKKK..','..KSKSSK...','..KSSSSK...','...KKKK....','..KBBWBK...','.KBBBBBBK..','.KSKBBKSK..','..KKKKKK...'],
  food: ['......KKK..','...KKKYYOK.','..KYYYOYOK.','.KYYOYYOAK.','KYOYYYOAK..','KYYOYOAK...','KYWOAAK....','.KOOAK.....','..KKK......'],
  wood: ['......KKK..','.....KAAOK.','...KKAAAKK.','..KAOOKKAK.','.KOYYOAAOK.','KOYOOYOAK..','KOYAOYOK...','.KOYYOK....','..KKKK.....'],
  coins: ['....KKKKK..','...KYYYYYK.','...KOYYYOK.','..KKKKKKKK.','.KYWWYKYYK.','KYWYYOYKOK.','KYWOYOYKKK.','KOYYYOOYYK.','.KOOOOKKK..','..KKKK.....'],
  joy: ['.KKK...KKK.','KPPPK.KRRRK','KPWRRKRRRRK','KPRRRRRRRRK','.KRRRRRRRK.','..KRRRRRK..','...KRRRK...','....KRK....','.....K.....'],
  tree: ['.......KKKK','......KLLGK','KKKK.KLLGGK','KLLLKGKGKK.','KGLGGKGK...','.KKKGKGK...','....KGK....','....KGK....','..KKKAKKK..','.KOOOAOOAK.','..KKKKKKK..'],
  role: ['.KKKKKK....','KAAAAAAKK..','KOOOWOOOAK.','.KKKKKKAAK.','...KOK.KK..','...KOK.....','...KOK.....','..KAAAK....','..KOOOK....','...KKK.....'],
  bell: ['....KKK....','...KYYYK...','..KYWWYYK..','..KYWYYOK..','..KYYYOOK..','.KYYYYOOOK.','KOOOOOOOOOK','.KKKKKKKKK.','....KYK....','.....K.....'],
  board: ['.....K.....','..KKKAKKK..','.KYYYYYYYK.','.KWWKKKWWK.','.KWWWWWWWK.','.KWKKKKWWK.','.KWWWWWWWK.','..KKKKKKK..','....KAK....','....KAK....'],
};
function icon(kind, dim=false) {
  const palette = {K:'#5c3927',Y:'#ffce55',R:'#d45136',O:'#dd883c',A:'#9d562c',W:'#fff6d8',
    S:'#ffca90',B:'#4385a3',L:'#a6d246',G:'#42864c',P:'#fa8670'};
  const rows = art[kind] || art.board;
  const blocks = rows.map((row,y)=>Array.from(row,(p,x)=>p==='.'?'':`<rect x="${x}" y="${y}" width="1" height="1" fill="${dim ? (p==='K'?'#b9b8a8':'#efeee4') : palette[p]}"/>`).join('')).join('');
  return `<svg aria-hidden="true" viewBox="0 0 ${rows[0].length} ${rows.length}" shape-rendering="crispEdges">${blocks}</svg>`;
}

const lighting = {
  auto: t('Automatico, ora di Roma','Automatic, Rome time'),
  day: t('Giorno','Day'), dusk: t('Tramonto','Dusk'), night: t('Notte','Night')
};
function clock() {
  const now = rome.format(new Date());
  $('time').textContent = t('Roma ','Rome ') + now;
  const h = Number(now.slice(0,2));
  const auto = h>=20 || h<6 ? 'night' : h>=17 || h<8 ? 'dusk' : 'day';
  const light = mode==='auto' ? auto : mode;
  for (const b of document.querySelectorAll('[data-light]')) {
    b.setAttribute('aria-pressed',String(mode===b.dataset.light));
    label(b,lighting[b.dataset.light]);
  }
  $('play').toggleAttribute('hidden',motion);
  $('pause').toggleAttribute('hidden',!motion);
  $('motion').setAttribute('aria-pressed',String(motion));
  label($('motion'),motion?t('Ferma le animazioni','Pause animations'):t('Riprendi le animazioni','Resume animations'));
  if(data) scene.update({light,players:data.players,stage:data.tree?.stage,season:data.season,motion});
}
for(const button of document.querySelectorAll('[data-light]')) {
  button.onclick = () => { mode=button.dataset.light; clock(); };
}
$('motion').onclick = () => {motion=!motion;clock()};
motionPreference.addEventListener('change',()=>{motion=!motionPreference.matches;clock()});
$('labels').onclick = () => {
  const hidden = $('pins').classList.toggle('hide');
  $('labels').setAttribute('aria-pressed',String(!hidden));
};
setInterval(clock,30000);
clock();

const stages = {
  seed:t('Seme','Seed'), sprout:t('Germoglio','Sprout'), sapling:t('Alberello','Sapling'),
  tree:t('Albero','Tree'), blossom:t('Fioritura','Blossom')
};
const places = {
  valley:t('La valle','Valley'), bridge:t('Ponte','Bridge'), stores:t('Scorte','Stores'),
  jobs:t('Mestieri','Trades'), seed:stages.seed, board:t('Bacheca','Board'),
  bell:t('Campanile','Bell tower'), ada:t('Casa di Ada','Ada’s home'), nilo:t('Casa di Nilo','Nilo’s home'),
  house:t('Casa degli ospiti','Guest house'), sheep:t('Agnello','Lamb'), duck:t('Anatroccolo','Duckling'),
  journal:t('Diario','Journal')
};
function pins(){
  places.seed=stages[data.tree?.stage] || stages.seed;
  const pin = (id,css='',target=id) => `<button type="button" class="pin ${css}" data-place="${id}"
    data-go="${target}" aria-label="${places[target]}" aria-controls="panel"><span class="tag">${places[target]}</span></button>`;
  $('pins').innerHTML = pin('ada','subtle')+pin('nilo','subtle')+pin('house','subtle')+
    pin('tower','subtle','bell')+pin('cross','subtle wide','bridge')+
    pin('sheep','subtle')+pin('duck','subtle')+(data.tree?pin('sign','subtle','seed'):'')+
    pin('stores')+pin('jobs')+(data.tree?pin('seed'):'')+pin('bridge','below')+pin('board')+pin('bell');
  $('where').replaceChildren(new Option(t('Luoghi','Places'), ''));
  for(const [key,name] of Object.entries(places)){
    if(key!=='seed'||data.tree) $('where').add(new Option(name,key));
  }
}
$('where').onchange = e => { if(e.target.value) go(e.target.value); e.target.value=''; };
const job = id => data.jobs[id][lang];
const nextJob = () => data.jobOrder.find(key=>!data.roles.includes(key));
const goLink = (id,text,main=false) => `<a class="action${main?' primary':''}" data-go="${id}" href="#${id}">${text}</a>`;
const external = (url,text,main=false) => `<a class="action${main?' primary':''}" target="_blank" rel="noopener noreferrer" href="${esc(url)}">${text} ↗</a>`;
const actions = (...items) => `<div class="actions">${items.join('')}</div>`;
const title = (pic,tag,heading) => `<div class="kicker">${icon(pic)}${tag}</div><h2>${heading}</h2>`;
const note = text => `<p class="note">${text}</p>`;
const lamps = () => `<div class="lamps" aria-hidden="true">${Array.from({length:data.minimum},(_,i)=>icon('players',i>=data.players)).join('')}</div>`;
const row = (key,n) => `<div class="row"><span>${key}</span><b>${n}</b></div>`;
const signUp = () => external(issue(data.registration), t('Iscriviti su GitHub','Join on GitHub'), true);
const seedName = () => t('Un seme per il 2027','A seed for 2027');
const buttonVote = () => goLink('bell', t('Vai al voto','See ballot'),true);
const journalURL = () => $('archive').href;
const phaseName = () => data.founding ? t('La fondazione','Founding the village') :
  data.paused ? t('In pausa','Paused') : t('Turno ','Turn ')+(data.turn+1);
const signupHelp = () => note(t('Lascia 🎉 sul primo messaggio. Se è già evidenziata, sei iscritto. Ripremila per ritirarti.',
  'React with 🎉 on the opening post. If it’s highlighted, you’re in. Pressing it again cancels your sign-up.'));
function foundingPanel(){
  const needed = data.jobOrder.length, covered = data.roles.length;
  const next = nextJob();
  const nextLine=next ? t(`Prossimo arrivo · ${job(next)[0]}`,`Next arrival · ${job(next)[0]}`) :
    t('Tutti i mestieri sono coperti.','All trades are filled.');
  return title('players',t('Ponte dei fondatori','Founders’ bridge'),t('Un posto nella valle','A place in the valley'))+
    `<p>${t('Con 10 giocatori e 5 mestieri il primo controllo serale apre il voto sul nome.',
      'With 10 players and 5 trades, the first evening check will open the vote to name our village.')}</p>
    <div class="meters">${row(t('Giocatori iscritti','Registered players'),data.players+' / '+data.minimum)}${lamps()}
      ${row(places.jobs,covered+' / '+needed)}
      <div class="segments" aria-hidden="true">${Array.from({length:needed},(_,i)=>`<i class="${i<covered?'filled':''}"></i>`).join('')}</div>
    </div>`+note('<strong>'+esc(nextLine)+'</strong><br>'+t('Controlli dalle 21, ora di Roma.','Checks from 21:00 Rome time.'))+
    actions(signUp(),goLink('bridge',t('Incontra Ada','Meet Ada')),goLink('jobs',t('Chi è arrivato?','Who’s here?')))+signupHelp();
}
function votePanel(){
  if(data.founding){
    return title('bell',places.bell,t('Il voto è ancora chiuso','Voting is still closed'))+
      `<p>${t('La prima domanda sarà «Che nome diamo al borgo?».','Our first question will be “What shall we call our village?”')}</p>`+
      row(t('Giocatori','Players'),data.players+' / '+data.minimum)+row(places.jobs,data.roles.length+' / '+data.jobOrder.length)+
      note(t('Al primo controllo serale con entrambi i requisiti si aprirà una votazione separata. Il sostegno alle proposte è indipendente.',
      'When both targets are met at an evening check, a separate poll will open. Supporting ideas is independent.'))+
      actions(signUp(),goLink('jobs',places.jobs))+signupHelp();
  }
  const poll=data.poll;
  if(!poll) return title('bell',places.bell,t('Voto in preparazione','Preparing a ballot'))+
    note(t('La prossima scheda apparirà qui dopo la pubblicazione.','The next ballot will appear here when published.'))+actions(goLink('journal',places.journal));
  const options = poll.offer.options.map((o,i)=>`<li><strong>${['👍','❤️','🚀'][i]} ${str(o.label)}</strong><small>${str(o.effect)}</small></li>`);
  return title('bell',phaseName(),str(poll.offer.title))+`<p>${str(poll.offer.hint)}</p><ul>${options.join('')}</ul>`+
    note(data.paused?t('Una scelta valida farà ripartire il gioco al prossimo controllo serale.','A valid vote restarts the game at the next evening check.'):
      t('Chiusura prevista il ','Target close on ')+stamp(poll.due)+t(' · Roma',' · Rome'))+
    actions(external(issue(poll.number),t('Vota su GitHub','Vote on GitHub'),true))+
    note(t('Scegli una sola reazione fra le tre sul primo messaggio.','Choose just one of these three reactions on the opening post.'));
}
function eventText({kind,value}){
  if(kind==='players')return t(`Giocatori iscritti al borgo · ${value}`,`Registered players · ${value}`);
  if(kind==='tree')return ({
    seed: t('Abbiamo piantato il seme del 2027.','We planted the seed for 2027.'),
    sprout:t('Sono spuntate due foglie vicino al ponte.','Two leaves appeared by the bridge.'),
    sapling:t('Il seme è diventato un alberello.','The seed has grown into a sapling.'),
    tree:t('Il nostro albero è adulto.','Our tree has reached maturity.'),
    blossom:t('Prima fioritura sulla riva.','The first blossom by the river.')
  })[value];
  if(kind==='role')return t(`È arrivato il ${job(value)[0].toLowerCase()} con 7 razioni.`, `The ${job(value)[0].toLowerCase()} arrived with 7 rations.`)
    .replace('il esploratore','l’esploratore');
  if(kind==='vote')return t('Si apre il voto sul nome.','The naming ballot opens.');
  return value.title[lang];
}
function journalPanel() {
  const entries = data.events.map(ev=>{
    const report = ev.kind==='turn' ? `${repo}/blob/main/town/days/${String(ev.value.turn).padStart(4,'0')}${t('','.en')}.md` : `${repo}/commit/${ev.revision}`;
    return `<li><a href="${report}" target="_blank" rel="noopener"><time datetime="${ev.date}">${day(ev.date)}</time>${esc(eventText(ev))}</a></li>`;
  });
  return title('board',t('Diario','Journal'),t('La voce del borgo','The Valley Post'))+
    (data.story?`<p>${str(data.story.body)}</p>`:'')+`<ul class="events">${entries.slice(0,6).join('')}</ul>`+
    (entries.length>6?`<details><summary>${t('Altri eventi','Older events')}</summary><ul class="events">${entries.slice(6).join('')}</ul></details>`:'')+
    (data.founding && data.lastEvening ? note(t('Ultima sera elaborata · ','Last evening processed · ')+day(data.lastEvening)):'')+
    actions(external(journalURL(), t('Archivio su GitHub','Archive on GitHub')),goLink('valley',places.valley));
}

function sheet(key) {
  const d=data, {players,stats,tree}=d;
  const home=goLink('valley',places.valley);
  const progress=goLink('jobs',places.jobs);
  switch(key) {
    case 'valley': return d.founding ? foundingPanel() : votePanel();
    case 'journal': return journalPanel();
    case 'bell': return votePanel();
    case 'bridge':
    case 'wave':
    case 'arrival': {
      const waving=key==='wave', joined=key==='arrival';
      const headline = joined ? t('Una luce in più','Another light on the bridge') :
        waving?t('Ada ti fa un cenno','Ada waves back'):t('Benvenuto!','Welcome!');
      const line = waving ? (tree?t('Segui il sentiero fino al cartello rosso. C’è qualcosa che voglio farti vedere.',
        'Follow the path to the red sign. There’s something I’d like you to see.'):
        t('Vieni, ti presento i vicini.','Come and meet the neighbours.')) :
        t('Eccoti! Ti abbiamo tenuto un posto a tavola. Il pane è ancora caldo.',
          'There you are! We saved you a seat at the table. The bread is still warm.');
      return title('players',t('Ada · Ponte dei fondatori','Ada · Founders’ bridge'),headline)+
        `<p class="quote">${t('«','“')}${line}${t('»','”')}</p>`+
        row(t('Fondatori','Founders'),players)+lamps()+
        note(players>10?t('Dieci lanterne e una costellazione per chi si è unito dopo.','Ten lanterns and a constellation for everyone who joined later.'):
          t('Una lanterna per ogni iscritto. Il saluto di Ada è per tutti.','One lantern per founder. Ada welcomes every visitor.'))+
        (d.founding ? note(t('Il borgo riconta le 🎉 ogni mezz’ora circa. GitHub può impiegare più tempo.',
          'The village counts 🎉 about every half hour. GitHub may take longer.')) : '')+
        actions(waving ? goLink(tree?'seed':'jobs',tree?t('Segui il sentiero','Follow the path'):places.jobs,true) :
          goLink('wave',t('Ricambia il saluto','Wave back'),true),home,goLink('journal',places.journal));
    }
    case 'jobs': {
      const jobs=d.jobOrder.map(id=>{
        const [name,duty]=job(id), here=d.roles.includes(id);
        const status=here?t('Presente','Here'):id===nextJob()?t('Prossimo','Next'):t('In arrivo','Expected');
        return `<li><div class="row"><strong>${esc(name)}</strong><span class="${here?'':'pending'}">${status}</span></div><small>${esc(duty)}</small></li>`;
      });
      return title('role',t('Abitanti simulati','Simulated residents'),t('I mestieri del borgo','Village trades'))+
        `<ul>${jobs.join('')}</ul>`+note(t('Durante la fondazione arriva al massimo un abitante a sera.','At most one resident arrives per evening during founding.'))+
        actions(goLink('stores',places.stores),home);
    }
    case 'seed':{
      if(!tree)return sheet('valley');
      const steps=Object.keys(stages);
      const captions=[t('1 gennaio 2027','1 January 2027'),job('scout')[0],job('medic')[0],t('Voto sul nome','Naming vote'),t('Dal 1 gennaio 2028','From 1 January 2028')];
      const timeline=steps.map((s,i)=>`<li class="row"><span>${i<=steps.indexOf(tree.stage)?'✓':'○'} ${stages[s]}</span><small>${esc(captions[i])}</small></li>`);
      return title('tree',t('Prima proposta · 0x0DC','First proposal · 0x0DC'),seedName())+
        `<p>${str(tree)}</p><ul>${timeline.join('')}</ul>`+
        actions(external(issue(tree.number),t('Leggi la proposta','Read the proposal')),home);
    }
    case 'stores':
      return title('food',places.stores,t('Il magazzino','The storehouse'))+
        `<p>${t(`Nella dispensa ci sono ${stats.food} razioni per ${stats.population} abitanti.`,`We have ${stats.food} rations for ${stats.population} residents.`)}</p>`+
        `<ul>${Object.entries(resources).map(([k,name])=>`<li>${row(name,stats[k])}</li>`).join('')}</ul>`+
        note(d.founding?t('Ogni nuovo abitante porta 7 razioni. Il cibo resta intatto fino al primo turno.','Each new resident brings 7 rations. Food stays untouched until the first turn.'):
          t('L’archivio mostra l’effetto delle decisioni sulle scorte.','See how past decisions affected supplies in the archive.'))+
        actions(progress,goLink('journal',places.journal));
    case 'board':
      return title('board',t('Bacheca','Noticeboard'),t('Proposte dei cittadini','Citizen proposals'))+
        `<p>${t('Hai in mente un evento, un’opera o una regola? Racconta cosa cambierà nella valle.','Have an idea for an event, a building or a rule? Tell us how it would change the valley.')}</p>`+
        (tree?`<ul><li><a href="#seed"><strong>${seedName()} →</strong><small>${t('Accolta · ','Accepted · ')}${stages[tree.stage]}</small></a></li></ul>`:'')+
        note(t('Sostieni un’idea con 👍 sul primo messaggio. I responsabili valutano e provano le proposte. Il voto di gioco è separato.',
          'React with 👍 on the opening post to support an idea. Maintainers review and test proposals. Ballots are separate.'))+
        actions(external(issue('new?template='+t('proposta','proposal')+'.yml'),t('Proponi un’idea','Propose an idea'),true),
          external(repo+'/issues?q=is%3Aissue%20label%3Aproposal',t('Tutte le proposte','All proposals')),home);
    case 'ada':case 'nilo':case 'house':{
      const copy={
        ada:t('Ada ha portato il pane il primo giorno. Ogni volta che arriva qualcuno, aggiunge una sedia alla tavola.',
          'Ada brought bread on the first day. Whenever someone arrives, she pulls another chair up to the table.'),
        nilo:t('Qui vive Nilo. Ha piantato il cartello rosso vicino al ponte. Tiene il pennello a portata di mano per scriverci il nome del borgo.',
          'Nilo lives here. He put up the red sign by the bridge and keeps a brush ready to paint the village name.'),
        house:t('Qui fanno tappa i nuovi abitanti. All’ingresso trovi appesi gli attrezzi di chi è già arrivato.',
          'New residents stop here first. Look by the door for the tools of the people who have already arrived.')
      };
      return title('population',t('Le case della valle','Valley homes'),places[key])+
        `<p>${!stats.population?t('Le finestre sono buie. Il borgo aspetta di rinascere.','The windows are dark. The village is waiting to be rebuilt.'):copy[key]}</p>`+
        (key==='house'?note(d.roles.map(r=>esc(job(r)[0])).join(' · ')):'')+
        actions(goLink('bridge',t('Sul ponte con Ada','Meet Ada'),true),progress,home);
    }
    case 'sheep':case 'duck':{
      const sheep=key==='sheep',count=secrets.size;
      return title('joy',t('Segreti della valle','Valley secrets'),sheep?t('Il salto di Fiocco','Puff takes a leap'):t('Un tuffo per Pino','Pip takes a dip'))+
        `<p>${sheep?t('Fiocco ha imparato a saltare la staccionata. Per ora si allena al centro del prato.','Puff learned to jump the fence. For now, the middle of the meadow is safer.'):
          t('Pino cerca di nuotare controcorrente. Quando ti vede, disegna piccoli cerchi sull’acqua.','Pip tries to swim upstream. When he sees you, he draws little circles on the water.')}</p>`+
        note(count===2?t('Li hai trovati entrambi! Si danno appuntamento ogni sera sotto il ponte.','You found both! They meet under the bridge every evening.'):
          sheep?t('1 su 2 · Chi si è nascosto nell’ansa del fiume?','1 of 2 · Who is hiding in the river bend?'):t('1 su 2 · Chi salta nel prato a sinistra?','1 of 2 · Who is bouncing in the meadow on the left?'))+
        actions(goLink(key,t('Ancora!','Again!'),true),home);
    }
    default:return sheet('valley');
  }
}

const resources = {
  population:t('Abitanti','Residents'), food:t('Razioni','Rations'), wood:t('Legname','Wood'),
  coins:t('Monete','Coins'),joy:t('Felicità','Happiness')
};
const secrets=new Set();
function display(){
  $('phase').textContent = data.founding?phaseName():data.name+' · '+phaseName();
  $('season').textContent = {spring:t('Primavera','Spring'),summer:t('Estate','Summer'),
    autumn:t('Autunno','Autumn'),winter:t('Inverno','Winter')}[data.season];
  $('saved').textContent=t('Ultima novità · ','Last change · ')+stamp(data.updated);
  $('saved').href=repo+'/commit/'+data.revision;
  $('version').textContent='ForkTown '+data.version;
  $('voteNav').classList.toggle('live',Boolean(data.poll));
  $('terrain').alt=t('ForkTown, il ponte sul fiume e le case fra i ciliegi.','ForkTown, the river bridge and houses among cherry trees.');
  $('summary').innerHTML=Object.entries(resources).map(([key,name])=>
    `<a href="#${key==='population'?'jobs':'stores'}">${icon(key)}<span><strong>${data.stats[key]}</strong>${name}</span></a>`).join('');
  $('latest').innerHTML=data.events.slice(0,3).map(ev=>{
    const route={players:'bridge',role:'jobs',tree:'seed',vote:'bell',turn:'journal'}[ev.kind];
    return `<a href="#${route}">${icon(ev.kind)}<span><time datetime="${ev.date}">${day(ev.date)}</time>${esc(eventText(ev))}</span></a>`;
  }).join('');
  $('latest').hidden=!data.events.length;
  pins();clock();
}
function go(key, {replace=false, focus=false}={}){
  if(!(Object.hasOwn(places,key)||['wave','arrival'].includes(key))||(!data.tree && key==='seed')) key='valley';
  place=key;
  const active=['arrival','wave'].includes(key)?'bridge':key;
  if(active==='sheep'||active==='duck')secrets.add(active);
  const url=active==='valley'?'':('#'+active);
  const base=location.pathname+location.search;
  if(location.hash!==url)history[replace?'replaceState':'pushState'](null,'',base+url);
  for(const lng of ['it','en']) $(lng).href='?lang='+lng+url;
  $('panel').innerHTML=sheet(key);
  for(const pin of document.querySelectorAll('.pin')){
    if(pin.dataset.go===active)pin.setAttribute('aria-current','location');
    else pin.removeAttribute('aria-current');
  }
  for(const link of document.querySelectorAll('nav a')){
    const section=['board','bell','journal'].includes(active)?active:'valley';
    if(link.hash==='#'+section)link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
  scene.play(key==='bridge'?'arrival':key);
  if(focus){
    const target=$('panel').querySelector('h2');
    target.tabIndex=-1;
    target.focus({preventScroll:true});
    const section=$('map').getBoundingClientRect();
    if(section.top < -40 || section.bottom>innerHeight-100) $('map').scrollIntoView({block:'start'});
  }
}

document.addEventListener('click',e=>{
  const link=e.target.closest('a[href^="#"],button[data-go]');
  if(!data||!link||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
  e.preventDefault();
  go(link.dataset.go || link.hash.slice(1),{focus:true});
});
window.addEventListener('popstate',()=>{if(data)go(location.hash.slice(1),{replace:true})});

const lastCountKey='forktown:founders:v1';
let busy=false;
async function sync(){
  if(busy||document.hidden)return;
  busy=true;
  const timeout=new AbortController();
  const timer=setTimeout(()=>timeout.abort(),15000);
  try{
    const res=await fetch('village.json?check='+Math.floor(Date.now()/60000),{cache:'no-store',signal:timeout.signal});
    if(!res.ok)throw Error('Missing snapshot');
    const next=await res.json();
    if(next.repo!=='0x0DC/ForkTown-Live'||!/^[a-f0-9]{40}$/.test(next.revision))throw Error('Invalid snapshot');
    if(data?.revision===next.revision){$('network').hidden=true;return}
    const pic=new Image();
    pic.src='valley.png?v='+next.revision;
    await pic.decode();
    let previous=data?.players;
    try{
      const prior=localStorage.getItem(lastCountKey);
      if(previous===undefined && prior!==null) previous=Number(prior);
      localStorage.setItem(lastCountKey,String(next.players));
    }catch{ /* Storage is optional. */ }
    const welcome=next.players>previous && next.founding;
    const target=data?place:location.hash.slice(1)||'valley';
    data=next;
    $('terrain').src=pic.src;
    $('network').hidden=true;
    display();
    go(welcome && target==='valley'?'arrival':target,{replace:true});
  }catch{
    $('network').hidden=false;
    $('network').innerHTML=(data?t('Aggiornamento in ritardo. Vedi l’ultimo salvataggio disponibile.','Update delayed. Showing the last available save.'):
      t('Impossibile caricare il borgo.','Could not load the village.'))+
      ` <a href="${repo}">${t('Apri su GitHub','Open on GitHub')}</a> · <button type="button" id="retry">${t('Riprova','Retry')}</button>`;
    $('retry').onclick=sync;
  }finally{clearTimeout(timer);busy=false}
}
sync();
setInterval(sync,120000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden){clock();sync()}});
