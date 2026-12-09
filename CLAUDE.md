# fanta AstafacIle (ex FantaAsta)

Web app che assiste il fantallenatore prima e durante l'asta del fantacalcio (Classic e Mantra).
Specifiche complete: https://claude.ai/artifact/UhjsUVuc8JhdRa6yi4ieQx

## Stato attuale (prototipo v0.1)
- `index.html`: app in un solo file, HTML/CSS/JS senza dipendenze. Stato salvato in localStorage.
- Tre step: 1 Lega (modalità, formato, tipo d'asta, partecipanti, crediti, rosa, nomi), 2 Strategia (modulo, budget per reparto, obiettivi con alternative simili e abbinamenti, piano d'asta), 3 Asta live (split view: ricerca con autocompletamento + consiglio a sinistra, rosa/avversari/andamento a destra).
- Motore `evaluate(p)`: prezzo atteso = valore base × scala crediti/partecipanti × trend dei prezzi; prezzo massimo aggiustato per obiettivi, titolarità rispetto al modulo, fase d'asta (titolare economico a fine asta), scarsità del livello, crediti residui, budget di reparto e puntata massima (1 cr per posto vuoto).
- Dati: ~130 giocatori di ESEMPIO, non verificati per la stagione 2026/27.

## v0.2 (30/11)
- Mantra: rosa con numero di portieri e massimo giocatori (slider fino a "nessun limite"); posizioni per modulo in `SCHEMI` (DA VERIFICARE sul regolamento fantacalcio.it, compreso il ruolo B braccetto); copertura delle posizioni nella rosa e nei consigli.
- Obiettivi per slot (1°, 2°, 3°, 4°+) al posto di Alta/Media; slot suggerito = classifica nel ruolo / numero partecipanti, evidenziato in arancione.
- Asta live: cronometro con ritmo e fine stimata, mini campo con i ruoli del giocatore, pannello "Il punto della situazione" (ultimo acquisto, crediti per posto, piano ricalcolato, reparto da coprire, obiettivi persi, rivale più pericoloso).
- Piano adattivo: i crediti rimasti si ridistribuiscono sui reparti ancora aperti (`adaptiveBudget`).

## v0.4 (30/11) – motore
- Proiezione 2026/27 (`projRaw`): FM pesata 2 stagioni (35/65 per presenze) con regressione alla media del ruolo (K=8), presenze attese da storico + titolarità, correzioni rigori e "sensazioni" dell'utente (`TAGS`, salvate in `state.tags`).
- Valore (`model`): punti sopra il rimpiazzo (rimpiazzo = n×REP_PER_TEAM nel ruolo, minimo media ruolo −0,22) ; crediti liberi della lega divisi per ruolo con MARKET_SHARE e nel ruolo 60% numeri (VORP^0,9) + 40% mercato (quotazione `v`). Con dati reali il mercato = prezzi mediani nelle aste.
- Inflazione live (`inflation`): crediti liberi rimasti ÷ valore dei giocatori ancora da comprare; trend per ruolo calcolato su prezzo pagato / prezzo atteso al momento della vendita (`sale.exp`).
- Probabilità alternative: 1 − q^k con q = domanda avversari nel ruolo ÷ offerta rimasta.
- ATTENZIONE: storico 2024/25 e 2025/26 generato (`season`, `history`), NON reale. Da sostituire con la fonte dati scelta.

## v0.5 (30/11) – feature distintiva: probabilità di vittoria
- `winProbs(extra, excl)`: rose virtuali (comprati + posti vuoti riempiti col miglior libero alla portata dei crediti, `virtualRoster`/`phantom`), formazione migliore (`bestLineup`; la tua col tuo modulo), simulazione Monte Carlo di 38 giornate × 160 stagioni (`simulate`) con formato calendario / punti / F1. Seme fisso → differenze tra scenari stabili.
- Barra "Probabilità di vincere la lega" in cima all'asta; nella scheda "Impatto sulla vittoria": delta se lo prendi tu, delta se lo prende il rivale più pericoloso, prezzo di pareggio ("conviene fino a"), prezzo di blocco ("per non regalarlo a X").
- "Formazione ideale" sotto la rosa: migliori 11 nel tuo modulo con i buchi in rosso, panchina in ordine di importanza.
- Decisione: niente asta condivisa (prodotto venduto al singolo, uso esclusivo); voce messa da parte (troppo rumore in asta).

## v0.6 (30/11)
- Profilo tecnico per ruolo (`ADV`, `advRaw`, `advAll`): statistiche avanzate per 90' con percentili nel ruolo, indice qualità 0-100, stile di gioco (`playStyle`), commento (`advComment`). Entra nella proiezione: gol − xG (regressione) e indice qualità vs percentile di fantamedia. Dati di ESEMPIO; mappatura sugli ID statistiche Sportmonks nel commento sopra `ADV`.
- Probabilità di vittoria rifatta: completamento rose con curva qualità-prezzo tipica e monotona (`typical`, coda di riserve `TAIL`), budget 3:1 titolari/riserve, RNG separato per squadra (scenari confrontabili), moduli scelti con forza attesa incluse le sostituzioni (`lineupValue`). Prezzi limite ("conviene fino a", "per non regalarlo") calcolati con la forza attesa deterministica (`strengths`), non con la simulazione.

## Dati – Sportmonks: RISPOSTA RICEVUTA (2/12, Kim, Team Sportmonks) – conservare la mail come consenso scritto
- Piano Starter 29 €/mese + IVA adatto sia alla beta gratuita sia al prodotto a pagamento: NON serve una licenza commerciale personalizzata. 5 competizioni (Serie A inclusa), statistiche richieste "subject to data coverage".
- Stagione in corso + 2 precedenti incluse; stagioni storiche extra con add-on Historical Data, 29 € una tantum.
- Consentito sviluppare e monetizzare indicatori e valutazioni proprie, purché i dati grezzi non vengano ridistribuiti o rivenduti.
- Consentito archiviare, elaborare e mettere in cache i dati sulla nostra infrastruttura per il funzionamento dell'app; mostrare i dati richiede abbonamento attivo.
- Attribuzione gradita ma non obbligatoria. Loghi dei club e foto dei giocatori NON inclusi: diritti a carico nostro (non usarli).
- Prova gratuita di 14 giorni una tantum da MySportmonks, serve carta, disdire prima della scadenza.
- NOTA TECNICA: dal workspace cloud di questa sessione api.sportmonks.com non è raggiungibile (rete limitata). Lo script di scaricamento va eseguito con Claude Code sul computer di Iacopo (o su un server); poi il CSV si carica dall'area #admin.

## Dati – Sportmonks (verificato 30/11)
- Statistiche avanzate presenti (contrasti, intercetti, respinte, duelli, passaggi e %, passaggi chiave, grandi occasioni, dribbling, tiri, tiri in porta, xG come add-on, parate, errori da gol). Mancano xA e tocchi.
- Termini di servizio art. 6.3: uso "solo personale e non commerciale"; art. 6.2: vietati riproduzione, archiviazione e messa a disposizione a terzi senza consenso scritto; art. 2.3: le condizioni del singolo abbonamento prevalgono. => serve un accordo commerciale scritto prima di vendere. Piano gratuito: solo Danimarca e Scozia.

## v0.7 (30/11) – dati da file
- Formato standard CSV (una riga per giocatore e stagione), modello in `dati/modello-dati-giocatori.csv` (generato dai dati di esempio). Colonne in `COLS_REQ`, `COLS_OPT`, `COLS_ADV`, `COLS_TXT`.
- Import SOLO nell'area riservata (indirizzo con #admin, `isAdmin`): l'utente finale non carica nulla, l'app uscirà con i dati già pronti. `buildDataset`, `useDataset`, salvato nel browser; i calcoli usano lo storico del file (`p.hist`), le statistiche avanzate del file (`advFromFile`, profilo solo se ci sono tutte le colonne del ruolo) e il `giudizio_giornali` ("Dicono i giornali").
- Strategia dati decisa: due strade in parallelo, entrambe nello stesso file: (1) dati oggettivi (licenza o raccolta propria di statistiche di base da più fonti, da validare con un legale), (2) sintesi nostra dei giudizi della stampa, solo da testate che non vietano l'analisi automatica.

## Prova dati reali (30/11)
- 5 giocatori (Svilar, Dimarco, McTominay, Lautaro, Malen) con dati 2026/27 dopo 13 giornate da fantacalcio.it e sintesi delle pagelle delle giornate 10-13 (oggetto `REAL`). Formato compatto deciso: UNA frase + 2-3 segnali brevi (verde/arancione), niente paragrafi.
- Lezioni: dati oggettivi sparsi e incoerenti tra siti; lettura automatica delle pagelle con errori (voti doppi, giocatori mancanti) → serve script con controlli; ~1 pagina per squadra per giornata (~760 a stagione); servono 2-3 testate incrociate.

## Layout Asta live (1/12) – deciso con Iacopo da schizzo
- Su computer (≥1100px) tutta l'asta in UNA schermata, niente scroll di pagina: colonna sinistra larga (probabilità di vittoria, giocatore chiamato, scheda giocatore, statistiche avanzate chiuse in fondo), colonna centrale (avversari + andamento, punto della situazione), colonna destra (la tua rosa con scheda "Formazione ideale", ultimi acquisti). Ogni riquadro scorre da sé; nella scheda la barra "Chi l'ha preso?" resta fissa in basso.
- Su telefono le colonne si impilano.
- Scheda giocatore (1/12, secondo schizzo): SENZA scroll. Riga 1: nome/squadra/slot/etichetta + offri fino a, affare sotto, prezzo atteso + verdetto. Riga 2: impatto sulla vittoria | campo + proiezione (FM attesa, presenze, valore). Riga 3: titolare/2 motivi + "possono contendertelo" | stagione (6 numeri + segnali). In fondo la barra acquisto. "Come l'ho calcolato", sensazioni, tutti i motivi e statistiche avanzate stanno nel riquadro chiuso sotto la scheda. Principio: schermata d'asta snella.

## v0.9 (1/12)
- Prezzi unificati: "Offri fino a" = `priceLimit(p)`, il prezzo più alto al quale la tua squadra finale (lui + resto della rosa completato con i crediti rimasti, ai prezzi attesi, `completeTeam`) è più forte di adesso; +15/10/5% se obiettivo da 1°/2°/3° slot; tetto alla puntata massima. "Affare sotto" = 75% del minore tra prezzo atteso e limite. "Prezzo atteso" = valore × inflazione × trend. Il riquadro impatto non ripete più il limite: mostra solo variazioni di probabilità e il prezzo per bloccare un rivale.
- Avversari sintetici: righe ordinate per puntata massima, crediti, posti mancanti per ruolo (regge 9 avversari).
- Grafica: stile svizzero (Vignelli/Noorda). Inter, nero su grigi caldi, ruoli pastello con testo nero, solo due colori di interfaccia (verde tenue = conviene, rosso mattone = attenzione). Azioni e selezioni in nero.
- Da ricordare (Iacopo): il prezzo deve nascere dal ragionamento "budget per reparto + giocatori che servono per chiudere una rosa competitiva + statistiche della scorsa stagione".

## v1.0 (1/12) – prezzo personale miscelato
- "Offri fino a" = (1−w)·PIANO + w·SQUADRA, con w = 0,1 + 0,8 × (giocatori comprati / posti): rosa vuota 90% piano, metà rosa 50/50, ultimi posti 90% squadra. Nella scheda sotto il numero: "piano X · squadra Y · peso squadra Z%".
- PIANO (`planPrice`): budget del reparto dalla Strategia meno speso, diviso per slot con `slotWeights` (titolari 1/k^1,1, riserve 0,25/k), slot = quello scelto negli obiettivi o suggerito; × qualità vs media della fascia (0,7–1,3); × inflazione e trend (0,8–1,25).
- SQUADRA (`priceLimit`): come v0.9. Le slot suggerite ora sono in cache (`slotMap`).
- Elemento di marketing deciso con Iacopo: "non il prezzo del giocatore, il prezzo per la TUA squadra" (rosa, obiettivi, andamento dell'asta).
- Layout: "Chi l'ha preso?" è un riquadro separato sotto la scheda (`renderBuy`); niente "Come l'ho calcolato"; sotto la schermata d'asta, scorrendo la pagina, riquadro "Profilo di …" (`renderDetail`) con tutti i motivi, alternative, sensazioni, giudizi e profilo tecnico. Barre di scorrimento sempre visibili + ombra in fondo ai riquadri con altro contenuto (`markScroll`). Intestazione scheda: nome e verdetto su una riga, i tre prezzi sotto (niente sovrapposizioni con nomi lunghi).

## v1.1 (2/12) – nome, logo, riparazione
- Nome scelto da Iacopo (2/12): **fanta AstafacIle** = proposta 03: "FANTA" piccolo spaziato sopra, "AstafacIle" grande con A e I in rosso mattone (#B9493A, fisso anche in tema scuro). Icona scelta: "fAI" (f bianca, AI salmone) su quadrato nero, `brand/icona-fAI.svg`, usata anche come favicon. (Prima proposta: fantAsta facIle.) Logotipo in Inter ExtraBold con la I maiuscola con grazie (variante cv08, altrimenti si legge "faclle"), A e I in rosso mattone. In `brand/`: proposte (PNG) e `wordmark.svg` (tracciati, colore via currentColor e --brand). Icona consigliata: "AI" su quadrato nero.
- Claim: "non il prezzo del giocatore, il prezzo per la tua squadra".
- Mail ai fornitori di dati INVIATE il 2/12 (Sportmonks, Goalserve, TheStatsAPI; API-Football via dashboard).
- Asta di riparazione (`config.fase`): in Lega per ogni squadra si incollano i giocatori rimasti (riconoscimento nomi con `parseRoster`/`matchName`, ignora numeri e ruoli) e i crediti disponibili. I giocatori già in rosa contano come posseduti a prezzo 0 (`preMap`, `roster`, `saleOf`), i crediti di partenza sono quelli inseriti (`baseCredits`); piano e prezzi si calcolano su quei crediti.
- Import rose da file (2/12): pulsante "Carica il file delle rose" (Excel via SheetJS 0.18.5 da cdnjs, o CSV). `parseRosterGrids` legge due formati: tabella (colonne Fantasquadra + Calciatore, opz. Crediti) e blocchi (nome fantasquadra sopra l'elenco, squadre affiancate o una per foglio, "Crediti residui" letti dalle celle). Poi "Quale squadra è la tua?" e le rose riempiono la riparazione. File di prova in `dati/esempi-rose/`. Il formato esatto degli export di Leghe Fantacalcio e Fantacalcio Online non è documentato: da verificare con un file vero.
- In riparazione spariscono i riquadri Composizione della rosa e Rosa Mantra.
- Crediti extra per la riparazione: "a tutte le squadre" (`rip.extraAll`) + per squadra (`teams[i].extra`), sommati ai crediti disponibili (`baseCredits`). Se mancano i miei crediti, la scheda mostra "Mancano i crediti" invece di "Lascia" (bug segnalato da Iacopo il 2/12).
- Obiettivo: MVP gratuito per le aste di riparazione di gennaio 2027; a pagamento dalla stagione 2027/28.

## Decisioni UI (30/11)
- Non sommergere l'utente di statistiche: nella scheda in primo piano solo stile di gioco + indice qualità; il profilo tecnico completo sta in "Statistiche avanzate", chiuso, in fondo alla scheda.

## Altre fonti valutate (30/11)
- FBref / Sports Reference: vietato creare siti o strumenti con dati presi dal sito, vietato l'accesso automatico senza permesso scritto; dataset su richiesta da 5.000 $ con limiti di redistribuzione. Da gennaio 2026 non ha più le statistiche avanzate (Opta ha chiuso il feed).
- WhoScored: dati Opta (Stats Perform); termini non letti (pagina non raggiungibile), presumibilmente serve licenza Opta.
- Piano: sviluppare con dati di esempio, poi mail di presentazione per chiedere un accordo commerciale.

## Ricerca (30/11)
- Concorrenti diretti: FantAllenatore (4,99 €/stagione, semaforo e piano, dettatura push-to-talk), Fantanalisi (gratis + pass 9,99 €, prezzi da ~2.500 aste reali), FantaBird Kea (4,90 € per asta, dentro la loro stanza d'asta online), Fantalgoritmo (bot WhatsApp), FantaData (modello ML, listone).
- Differenziazione scelta da validare: ascolto continuo a mani libere per aste dal vivo + modello degli avversari dalle aste passate della lega.

## Prossimi passi
1. Fonte dati reale con licenza adeguata (verificare uso commerciale).
2. Vincoli di ruolo Mantra.
3. Riconoscimento vocale del giocatore chiamato.
4. Pagamento, landing page, slide di presentazione.

## v1.2 — Strategia guidata (AI)
- Pannello in cima a Strategia "Non hai studiato? Lascia fare all'AI": stile (conservativa/equilibrata/aggressiva), dove spendere (attacco forte P7 D13 C27 A53 / equilibrato P8 D16 C30 A46 / solida dietro P11 D21 C30 A38), modulo, modificatori (difesa +3 D da A, portiere +2 P da A), scommesse 0/2/4, squadra del cuore, squadre preferite.
- "Crea i miei obiettivi": imposta piano e modulo, genera obiettivi {gen:true, why} per titolari + 1 riserva per reparto, scegliendo per ogni posto il miglior val() con fairOf ≤ prezzo di piano × cap di stile, tenendo crediti per i posti restanti. Sostituisce solo gli obiettivi AI precedenti; quelli manuali restano.
- Cuore: almeno un giocatore (≤12% budget). Scommesse: fair ≤ 2,5% budget, upside su proiezione FM, entro budget.
- Stato in state.ai.

## v1.3 — Stagione e dati automatici
- Tab "4 Stagione": giornate giocate/totali + classifica (punti e fantapunti; per formato punti solo fantapunti). "Aggiorna probabilità" simula le giornate restanti (simulate(...,init) parte da punti e fantapunti attuali) con le rose di roster(i). Storico in state.season.hist (una istantanea per giornata), linea tu vs rivale. Calendario reale non noto: girone all'italiana ripetuto.
- Formazione consigliata nel tab Stagione (xiHTML riusato); diventerà per giornata con formazioni probabili (Sportmonks Expected Lineups è add-on da 159–199 €/mese solo su Growth/Pro: per ora modello nostro).
- Il sito carica da solo giocatori.csv (o dati/giocatori.csv) accanto alla pagina, salvo #admin. Per il sito di prova: cartella con index.html + giocatori.csv su Cloudflare Pages (caricamento diretto), mai nel repo pubblico.

## v1.4 — Taratura sui dati veri Sportmonks (2/12 sera)
- Stagione in corso: giornate giocate = max presenze della stagione; presenze riportate a 38; commento relativo alle giornate.
- Regressione verso la media del ruolo stimata sui dati (correlazione FM 2024/25→2025/26): REGR_K P40 D18 C20 A25.
- Curva prezzi: esponente per ruolo scelto perché i primi 3 prendano la quota di crediti di un'asta vera (REF_TOP3, lega da 8 a 500, media dei primi 3). Rivisti con Iacopo: P 40·28·18, D 45·36·30, C 75·55·45, A 175·135·110.
- lineupValue riscritto come la simulazione (riserve a cascata con disponibilità che si consuma): prima favoriva la panchina profonda, gli avversari sceglievano il 3-5-2 e "Tu" partiva al 20% invece del 12,5%.
- Fix: crash con dati senza statistiche avanzate complete; profili REAL disattivati con dataset caricato.
- Aperto: prezzo squadra dei portieri a inizio asta altissimo (Svilar 123): pesa poco (10%) all'inizio ma va rivisto.

## v1.5 — Consigli oggettivi/proiettivi, asta alfabetica, partite disponibili
- Una sola FM (la nostra); come si calcola va spiegato nella landing page. Niente regolazioni di "fiducia" per l'utente (decisione di Iacopo: semplicità).
- Strategia → Consigli: Oggettivi (ultime due stagioni pesate per presenze) / Proiettivi (+ ultime 5 partite contate doppie, tendenza tra stagioni ×0,25 (ridotta se la stagione è in corso), età: ≤23 fino a +0,10, ≥32 fino a −0,10, regressione ×0,7). Default oggettivi.
- Nuove colonne facoltative: partite_disponibili (presenze contate sulle partite in cui era in squadra), fm_ultime5, presenze_ultime5, eta. Da generare con lo script Sportmonks.
- Tipo d'asta "Alfabetica": ordine P→D→C→A, cognome A→Z (ultima parola o da particella De/Di/Van…). "Prossimo in ordine" chiama il successivo; card e obiettivi mostrano n° nell'ordine e quanti della stessa fascia (prezzo atteso ±30%) escono dopo. Effetto sui prezzi non codificato: le fonti si contraddicono, lo misureremo con le aste della beta.

## v1.6 — Scheda giocatore "B" (scelta da Iacopo il 2/12)
- Colonna della decisione a sinistra (sfondo --accent): verdetto, Offri fino a grande, affare/atteso, vittoria se lo prendi (+ se va al rivale, prezzo per bloccarlo). A destra: nome, statistiche in una riga, 3 motivi (posto in squadra, ordine alfabetico o crediti dopo, contendenti), "Se te lo soffiano" (3 alternative cliccabili), link al profilo completo sotto.
- Campetto e mini-stagione tolti dalla card; la proiezione è nel profilo sotto.
- Barra probabilità: a inizio asta (nessuna vendita) tutti alla pari invece del rumore della simulazione.
- Bozza grafica: https://claude.ai/artifact/Scix6gvknjzH6R512bfmZi

## Da riprendere il 3/12 (chiesto da Iacopo)
1. Grafica definitiva: risolvere, sintetizzare e snellire la pagina; valutare modalità "base" e "pro" (pro = più dati).
2. Usare il cervellone (proiezioni, simulazione, probabilità) per il tool "schiera formazione".
3. Visione prodotto: landing page accattivante + tool schiera formazione + tool aste (forse una quarta parte).
- Sito di prova: cartella sito/ (index.html + giocatori.csv) su Cloudflare Pages, mai nel repo pubblico. Aste di prova con un amico sabato 5 e domenica 6/12.
- Feedback di Iacopo sulla v27 (2/12 sera), da affrontare il 3/12:
  - schermata asta caotica, da rivedere pesantemente e sintetizzare; forse basta anche rivedere la grandezza dei font;
  - scheda giocatore "piena di slider" (barre di scorrimento dentro la card su schermi bassi): deve stare tutta senza scorrere;
  - con la rosa vuota ogni giocatore risulta "Titolare in attacco nel tuo 3-4-3": la frase va resa significativa (es. dire quale posto occuperebbe tra gli obiettivi o tacerla a inizio asta);
  - aggiungere la modalità pro (base = essenziale).

## Decisioni grafica 3/12 (bozza Base/Pro approvata, da portare nell'app)
- Tutto in una pagina 1440×900: niente scorrimento verticale/orizzontale, niente barre dentro i riquadri ("no slider"). Se un contenuto cresce si adatta il riquadro, non compare la barra.
- Rosa (Elenco): una colonna finché ci sta; quando sforerebbe passa da sola a due colonne (misurare scrollHeight > clientHeight → classe due-colonne, column-fill:auto, reparti mai spezzati). Barra solo come ultima risorsa.
- Crediti dei rivali e Ultimi acquisti: righe distribuite su tutta l'altezza; carattere in base al numero di squadre (Base 18/15/13,5 px per 6/8/10; Pro 16/15/13,5), colonne in em. Ultimi acquisti mostra tanti acquisti quanti gli avversari; lo storico completo va in "La mia lega".
- In Pro anche la barra "Probabilità di vincere" ha tante caselle quante le squadre.
- Header: Crediti e Rosa grandi (Base 32 px, Pro 28 px); Vittoria/Tempo più piccoli.
- Nav: Home · La mia lega · Asta (Strategia → Asta live) · Stagione. Toggle Base/Pro.

## Idee dal brainstorming del 3/12 (Iacopo: "se te l'ho dette le voglio") — da integrare
- Formazione = la parte più usata nell'anno: deve essere ben visibile da subito (iscrizione, landing, nav), non una sezione secondaria; l'interfaccia attuale va rifatta con la stessa cura dell'asta.
- Motore formazione: base = massimizzare i punti attesi propri (vince chi fa più punti); avversario solo come rifinitura nei ballottaggi (sfavorito → più rischio, favorito → più sicurezza). Riusa proiezioni, lineupValue e simulazione (delta probabilità per giornata).
- Distinzione vs altri siti: continuità con l'asta (lega/rosa/avversari già dentro), spiegazione in parole semplici del perché, collegamento con la riparazione di gennaio (dove la rosa perde punti ogni settimana).
- Note "da tifoso" (forma recente, stesso periodo dell'anno scorso, contro quella squadra, ex squadra): mostrate come seconda riga/curiosità, separate dal consiglio, peso solo nei ballottaggi stretti. Dati: due stagioni Sportmonks.
- Radar "Moneyball": gregari non top da 6,5 fisso, con statistiche diverse per ruolo (centrali: contrasti vinti, intercetti, duelli aerei, spazzate; terzini: cross, progressioni; centrocampisti: passaggi chiave/filtranti; ali: dribbling, tiri). Set da proporre a Iacopo dai dati Sportmonks. Utile in asta (obiettivi, calderone) e in formazione.
- Piani a scalini: solo asta a X; asta + formazione tutto l'anno a X + ~2,99 €.
- Concorrenza (ricerca 3/12): Fantanalisi (prezzo equo, tabellone live con crediti rivali, "rilancia fino a/molla", formazione; Pass 9,99 €/stagione) è il più vicino; SuperAsta 14,99/19,99; FantaData 9,90; FantaMaster Premium 9,99; FantaAsta (Fantacalcio.it) gratis ma solo gestionale. Prezzo di mercato 10-20 €/stagione. Non possiamo dire "il primo tool d'asta". Distintivi: quanto cambia la probabilità di vincere il campionato se compri, rivale vero, calderone, grafica tutta in una pagina, tono.
- Sportmonks: prova fino al 16/12, decidere entro il 14/12. Prima della scadenza scaricare tutto quello che serve (incluse statistiche dettagliate per il radar) e verificare nei termini se i dati scaricati restano utilizzabili dopo un'eventuale disdetta.
- Opzione "Sono il battitore" in Strategia (chiesta da Iacopo il 3/12): solo se è spuntata, nella schermata d'asta compare il pulsante "Estrai il prossimo" accanto alla ricerca. Il tool estrae il giocatore da chiamare: a caso tra i non ancora chiamati (asta random, rispettando l'eventuale ordine per ruolo P→D→C→A), oppure il successivo nell'ordine (asta alfabetica, già fatto con "Prossimo in ordine"). Senza la spunta il pulsante non c'è.
- Testi decisi il 3/12: "Se te lo aggiudichi · % vittoria 11% → 19%"; "Se lo prende Marco scendi al 9%, lui sale al 27%. Pur di non lasciarlo a lui, vale fino a 195."; sotto Offri fino a: "a metà tra il tuo budget (163) e quanto vale per la tua rosa (177)"; riga rossa evidenziata "Con l'asta di oggi ~172" (prezzo adattivo, anche in Base); numeri del giocatore in riquadri; Vittoria in alto in un riquadro piccolo.

## v2.0 (3/12 notte): nuova grafica nell'app
- Landing come pagina iniziale (tab "home", senza intestazione dell'app); i pulsanti "Provalo gratis" portano a La mia lega.
- Intestazione nuova: logo → home; La mia lega · Asta · Stagione; dentro Asta i passi "Strategia › Asta live"; Crediti e Rosa grandi; Vittoria in riquadro piccolo (Base) o Tempo (Pro); interruttore Base/Pro (state.mode).
- Asta live ricostruita (renderAsta, renderCard, renderPool, renderMine, renderRivals, renderOpps, renderPlan, renderTrend): tutto in una pagina; fitAsta() calcola l'altezza e sotto 1360×880 applica zoom invece dello scroll. Sotto 900 px di larghezza si impila e scorre (telefono).
- Strategia: opzione "Chi chiama i giocatori?" (config.battitore si/no): solo con "Sono il battitore" compare "Estrai il prossimo".
- Riquadro "Chi l'ha preso?" in una riga, nomi brevi (Avv. N / AN in Pro). Rivali e Ultimi acquisti con carattere secondo il numero di squadre (oppFont).
- Prezzo atteso = baseFair (inflazione), "Con l'asta di oggi" = fairOf (inflazione × andamento del ruolo).
- Correzione: "Se lo prendi a X ti restano -N cr" non compare più quando i crediti non bastano.
- I vecchi test UI in scratchpad (CB.js, AI.js, SE.js, MODE.js, FK.js) cercano elementi della v1 e vanno in timeout; i test del modello (NEW.js, AUG.js) danno gli stessi valori di prima.

## Da fare il 4/12 (chiesto da Iacopo la sera del 3/12)
- Strategia da rivedere completamente.
- Chi compra solo la stagione (senza asta) deve poter caricare la propria rosa e quelle della lega: stesso import delle rose esportate dai siti (oggi è solo in Lega → asta di riparazione).
- Simulare un'asta completa: servono esportazioni vere di una lega (rose in Excel da Leghe Fantacalcio / Fantacalcio Online) chieste a un amico; nel frattempo una lega finta generata da noi per i test.
- Pagina di iscrizione (chiesta il 4/12): il pulsante "Iscriviti alla prova" della landing porta a una pagina dove le persone lasciano la mail. Usi: aggiornamenti, newsletter, accesso alla versione finale a prezzo calmierato, rinnovi. Serve: consenso separato per la newsletter (GDPR), informativa privacy, doppia conferma via mail; servizio email (es. Brevo/MailerLite, piano gratuito) o raccolta su Cloudflare (Pages Functions + D1).

## v2.1 (4/12): landing a schermate e pagina di iscrizione
- Iacopo ha scelto la landing "a schermate" (bozza LandingSlide): ogni sezione occupa uno schermo, scroll-snap e dissolvenze (animation-timeline: view(), solo dove supportato e senza "riduci movimento"). Sotto i 900px niente aggancio rigido e header non fisso.
- Hero con i 3 passi in una striscia; radar dei gregari sugli attaccanti (S. Esposito, Laurienté, Davis); chiusura chiara e centrata "Gennaio è gratis. Provalo all'asta di riparazione."
- Pulsanti: "Provalo gratis" (header) entra nell'app (La mia lega), per la prova con gli amici; "Prova l'asta di gennaio" scorre alla chiusura; "Iscriviti alla prova" apre la pagina di iscrizione (tab `iscrizione`).
- Iscrizione: email obbligatoria, nome libero (senza "facoltativo", deciso da Iacopo), niente campo squadre (tolto da Iacopo). Una riga informativa per le mail di servizio (niente spunta pre-selezionata, GDPR) + spunta libera per newsletter/offerte. Dopo l'invio: "Controlla la mail."
- Da collegare: costante `SIGNUP_URL` (vuota = nessuna mail parte e compare la nota "Versione di prova"); informativa privacy (ora solo testo, senza link).

## v2.2 (4/12 sera): importazione delle leghe Fantacalcio (asta di riparazione)
- Provata con la lega vera di un amico di Iacopo (Mantra, 500 crediti, rose senza limite, 8 squadre). I file dell'amico NON vanno nel repository.
- File riconosciuti, anche caricati insieme: listone "Quotazioni_Fantacalcio_*.xlsx" (Id, R, RM, Nome, Squadra, Qt.A M…; foglio Ceduti), rose CSV (blocchi "squadra,codice,costo" separati da "$,$,$"), rose XLSX (una colonna per squadra, "costo", "totale", asterisco = uscito dalla Serie A), Lista calciatori di "Leghe x FantaAsta" (= svincolati, include anche i ceduti).
- Con il listone l'abbinamento è per codice Fantacalcio. I nostri giocatori si abbinano al listone per nome, iniziali, club e ruolo (fallback senza ruolo: Fantacalcio mette Politano/Bernardeschi a centrocampo). Ruolo, club e ruoli Mantra li prendiamo da Fantacalcio. Chi manca nei nostri dati (44, quasi tutti terzi portieri) viene aggiunto con i dati di Fantacalcio.
- Asta di riparazione: all'asta vanno solo gli svincolati (listone meno rose, ceduti esclusi): 313 nella lega di prova. Crediti = budget − spesa (anche negativi: "deve svincolare").
- Svincoli: in La mia lega, per ogni squadra, "Svincoli" → si toccano i giocatori; tornano all'asta e la squadra recupera la quotazione Mantra attuale (regola della lega dell'amico).
- Prezzi in riparazione: l'inflazione conta un acquisto ogni ~6 crediti (non tutti i posti liberi, che con rose illimitate sarebbero infiniti) e può scendere sotto 0,4. Varela da ~140 a ~10 con ~80 crediti in tutta la lega.
- Da fare: mettere il codice Fantacalcio dentro giocatori.csv, così basta caricare le rose senza listone.
- Deciso da Iacopo (4/12 sera): all'utente deve bastare UN file, l'Excel delle rose (Esporta XLSX). Il listone Fantacalcio della settimana sta sul sito come `quotazioni.xlsx` accanto a giocatori.csv e l'app lo legge all'avvio: con quello ritrova codici, ruoli, club, quotazioni Mantra (valore di svincolo) e ricava gli svincolati (listone meno rose). Stesso risultato dei 3 file: 230 in rosa, 313 svincolati. Listone e lista svincolati caricati a mano restano come riserva.
- Da verificare prima del lancio: si possono ripubblicare le quotazioni Fantacalcio in un prodotto a pagamento? Il file sul sito oggi è scaricabile da chiunque abbia il link.
- Deciso con Iacopo (4/12, 20:15): niente quotazioni Fantacalcio nei calcoli. Allo svincolo l'utente scrive a mano quanti crediti recupera (regola della sua lega). Il listone resta solo per riconoscere i giocatori (codice, nome, club) e per i ruoli Mantra, che nei nostri dati 2026/27 mancano.
- Senza listone, il solo Excel delle rose riconosce 225 giocatori su 230 (mancano chi non è nei nostri dati: Buongiorno, Torriani, Grabara, Rodriguez Je., Zambo Anguissa) ma senza ruoli Mantra. Per diventare indipendenti dal listone: ruoli Mantra nostri (da Sportmonks) e codici Fantacalcio dentro giocatori.csv.

## Simulazione riparazione (4/12 sera) sulla lega di prova
- 8 squadre, svincoli per chi era in negativo, ~45 chiamate fino a crediti esauriti. Nessun errore, nessun credito negativo, pagine che stanno nello schermo (1440×900, 1366×768, telefono).
- Corretti: rose senza limite → niente tetto ai portieri (SS Ucciolo ne ha 4), ma oltre i portieri indicati in Lega il consiglio scende a 1 cr; in riparazione un doppione/riserva non va oltre ~1,5× il prezzo e un titolare oltre ~3× (prima un difensore da 1 cr usciva "fino a 24" perché non c'era altro da comprare); a crediti finiti i prezzi non tornano più a quelli di agosto; "Infinity" e "undefined" nelle tabelle; La tua rosa in riparazione mostra per nome solo gli acquisti di oggi e conta gli altri; Piano per reparto nascosto in riparazione; pulsanti "Chi l'ha preso?" su telefono.
- Corretto con Iacopo (4/12, 20:45): nella sua lega gli svincolati si comprano solo nelle sessioni di mercato (agosto e gennaio), quindi dopo la riparazione i crediti non valgono nulla. Nuova opzione in La mia lega (pannello riparazione): "Si comprano svincolati durante l'anno?" Sì / No (predefinito No).
  - Sempre: il tetto lo decide chi resta da chiamare. Se tra i 40 svincolati migliori c'è chi migliora la tua formazione di più (oltre +15%), l'app ti fa tenere i crediti per lui ("Tieni X cr per …"). Se il giocatore non ti migliora, massimo 1 cr.
  - No: se non resta di meglio, si possono spendere tutti i crediti.
  - Sì: in più resta il tetto di prima (riserva ~1,5× l'atteso, titolare ~3×) per tenersi crediti per l'anno.

## 5/12 mattina
- Idea di Iacopo da mettere in evidenza (landing e pagina Formazione): "la combo". Un titolare in dubbio con il cambio giusto in panchina può valere più di un titolare certo (es. Gabriel 60% + Bartesaghi = 6,5 contro Di Lorenzo certo 6,1). Aggiunta come quarto punto nella sezione Formazione della landing (bozza e app) e come riquadro "La combo" nei ballottaggi della tavola Formazione.
- Calcolo previsto dei ballottaggi (non ancora nell'app): punti attesi della giornata = P(gioca) × resa se gioca + P(non gioca) × resa del primo cambio del ruolo; resa corretta per forma e avversario; con "Prudente/Spregiudicata" conta anche la variabilità (sotto: chi può fare il colpo; sopra: chi porta il 6).
- Sportmonks per le formazioni: "predictedLineups" automatiche (storico, infortuni, squalifiche) incluse nei piani non legacy; "Premium Expected Lineups" curate da analisti (notizie, conferenze, infortuni), ~87% di precisione in Serie A, add-on da 199 €/mese su piano Growth o superiore, disponibili "ore prima" del calcio d'inizio; nessuna percentuale per giocatore. Le probabili formazioni italiane (allenamenti seguiti dai giornalisti) non ci sono: la nostra % di gioco va calcolata da noi.
- Budget dati deciso da Iacopo (5/12): restare sul piano Starter (29 €/mese + IVA), niente add-on da 199 €. Fonti italiane di probabili formazioni (Fantacalcio.it con % di titolarità, Fantacalcio-Online con sintesi Fc/Gazzetta/Sky ogni ora, Starting11, SOS Fanta, Sky, FantaMaster): nessuna API, riuso commerciale da concordare. Piano: % di gioco nostra (predictedLineups + sidelined + minuti recenti) + correzione con un tocco da parte dell'utente + link alle loro pagine; più avanti eventuale accordo (Fantacalcio-Online, Starting11).
- `scripts/controlla_formazioni.py` (solo libreria standard): verifica sul piano attuale quali include delle partite funzionano (predictedLineups, sidelined, expectedLineups…), stampa le formazioni previste e gli assenti delle partite dei prossimi giorni, salva il grezzo in dati/sportmonks/. Da lanciare sul PC di Iacopo (il token sta solo lì) e ripetere a metà settimana per capire quanto prima escono le formazioni previste.
- Deciso da Iacopo (5/12, 9:32): come gli altri tool, i dati della formazione si aggiornano fino all'ultimo momento utile, cioè l'inizio del primo anticipo della giornata (scadenza per schierare). Per le partite successive alla scadenza le formazioni previste potrebbero non esserci ancora: lì vale la nostra % di gioco dal modello.
  - Serve un aggiornamento automatico lato server (il sito oggi è statico): proposta Cloudflare Worker con cron (es. ogni ora in settimana, ogni 15' nelle ultime 6 ore prima della scadenza) che chiama Sportmonks con il token salvato come secret di Cloudflare (mai nel repo) e pubblica un JSON per l'app. Nella pagina Formazione mostrare "dati aggiornati alle hh:mm" e il conto alla rovescia alla scadenza.
- Commenti di Iacopo del 5/12 sulla bozza (non inviati a Claude: vanno letti a mano con la lista commenti):
  - "Chi te lo contende": testi meno da AI, più "da bar" (frasi corte e dirette). Riscritti in Base, Pro e nell'app (IL PERICOLO VERO; "Marco ha 240 crediti e gli mancano 5 attaccanti: questo lo vuole."; "se Marco si ferma sotto 150, è tuo"; "Non ci pensano nemmeno: …"). Linea da tenere per tutti i testi.
  - Formazione: al posto di "Copia la formazione" → "Condividi la formazione": immagine con logo e 11 schierati, per storie e gruppo WhatsApp della lega.
  - Formazione: sul campo i giocatori sono verdi (giocano), gialli (in dubbio), rossi (non giocano), con la % di gioco. Toccando un giocatore giallo o rosso compare il riquadro del ballottaggio con l'alternativa e il consiglio; toccando un verde "Gioca al xx%" con il perché e i punti attesi. Il campo parte dalla formazione della giornata prima.

## 5/12 pomeriggio: riparazione rivista dopo la prova di Iacopo
- Risultato Sportmonks (Claude Code sul PC di Iacopo): con lo Starter funzionano predictedLineups, sidelined (infortuni e squalifiche, con categoria), metadata, lineups; expectedLineups no (403). Le formazioni previste ci sono per le partite dei prossimi ~2-3 giorni (fino a ~54 ore prima: 9 partite su 19), non per la settimana dopo. Titolari previsti = type_id 111384 (le ufficiali usano 11): script corretto.
- Consigli in riparazione rifatti: niente "doppione", budget di reparto o "posti da chiudere". Conta se entra nei tuoi 11, al posto di chi e quanti punti a giornata porta (ripAlt + bestLineup prima/dopo). Prezzo massimo = prezzo di oggi + quota dei crediti in avanzo in proporzione ai punti portati, tenendo i crediti per chi ti migliora di più ed è ancora da chiamare. Ti migliora ma non ci arrivi → "Valuta: provaci, se nessuno va oltre X è tuo". Non entra nei 11 → 1 cr.
- In riparazione niente probabilità di vittoria (non conosciamo la classifica della lega): al posto "Se te lo aggiudichi · punti a giornata +2,4"; in alto il Tempo; niente barra probabilità né colonna "Vince".
- Svincoli rifatti: un solo campo "Chi viene svincolato?" con i nomi di tutte le rose, elenco per squadra con i crediti recuperati da scrivere e "Togli"; segnala le squadre in negativo senza svincoli.
- La tua rosa: anche in Base l'elenco della Pro (scelta di Iacopo).
- Strategia in riparazione: spariscono AI, budget per reparto e piano d'asta (classe .norip con body.rip).
- Da fare (chiesto da Iacopo): portare nell'app le nuove Strategia e Formazione della bozza; Strategia di gennaio dedicata.
- Script di scaricamento (`scripts/scarica_sportmonks.py`) ora su GitHub (commit b87e5f1 dal PC di Iacopo, token solo in .env). Il PC di Iacopo ora fa push su GitHub da solo.
- Formazioni previste dei prossimi 3 giorni: 9 partite su 9 con gli 11 titolari. Attenzione: Sportmonks a volte mette lo stesso giocatore tra i titolari previsti e tra gli infortunati (5/12: Bisseck, Østigård, Tiago Gabriel). Regola: infortunio o squalifica vince sulla formazione prevista (rosso, o giallo se "in dubbio").
- Corretto (5/12, segnalato da Iacopo): in Mantra + riparazione l'app diceva sempre "Rosa piena" perché il limite era rimasto a 25 e le rose della lega ne hanno 25-34. Ora se le rose caricate superano il limite la capacità diventa illimitata (anche su dati già caricati) e all'import il limite passa a "nessun limite".

## 7/12: riparazione "precisa da subito" (regole della lega, chi lo vuole davvero, classifica)
- Iacopo: in Mantra "Rosa piena" non esiste a meno che la lega non abbia un massimo dichiarato. Nuovo riquadro "Le regole della tua lega" nel pannello riparazione, subito dopo il caricamento del file:
  - Mantra: "C'è un numero massimo di giocatori in rosa?" No (predefinito) / Sì + massimo e portieri. Senza risposta vale nessun limite (`ripLimit()`, `config.rip.limite/max`). Segnala le squadre già oltre il massimo. Il vecchio trucco "maxRosa=41 all'import" è tolto. Il limite di agosto (`mantra.maxRosa`) non c'entra più con la riparazione.
  - Svincolati durante l'anno (spostato qui).
  - Classifica facoltativa: a somma punti o scontri diretti, giornate che mancano (predefinito 18), punti di ogni squadra (`rip.teams[i].pts`, `rip.clf`, `rip.giornate`).
- Chi lo vuole davvero (`ripDemand`): per ogni avversario si guarda se il giocatore entra nei suoi 11 migliori, al posto di chi e quanti punti a giornata gli porta. Lo vuole se entra nei suoi 11 con almeno +0,25 (o +0,4 da cambio) e ha almeno 2 crediti spendibili.
- Prezzo atteso in riparazione (`ripFair`): per ogni avversario che lo vuole, fin dove arriva = prezzo statistico × (1 + punti a giornata che gli porta), entro i suoi crediti; atteso = il più deciso, almeno lo statistico corretto per quanti lo vogliono (0 → metà, 1 → 0,85, 2 → 1, 3 → 1,15, 4+ → 1,25), mai oltre il più ricco +1. Il tuo massimo parte invece dal prezzo statistico (quanto vale per te).
- Verdetti: non entra nei tuoi 11 → Lascia (1 cr). "Valuta: provaci" solo se ti porta almeno +0,5 a giornata.
- Con la classifica: "Se te lo aggiudichi" mostra anche i punti fino a fine campionato e chi ti permette di passare (solo a somma punti); posizione accanto ai nomi; rivale diretto (vicino in classifica: entro max(20, 2,5 × giornate) fantapunti o max(6, giornate/2) punti a scontri diretti) che lo vuole con almeno +0,5 → il suo vantaggio conta metà come tuo nel prezzo; se a te non serve ma a lui sì → "Valuta: se va via sotto X, prendilo tu" (solo se gli svincolati non si comprano durante l'anno).
- Schermata d'asta in riparazione: "Affare sotto / Lo vogliono N squadre / Prezzo atteso"; Chi te lo contende dice chi lo vuole e al posto di chi entra; tabella rivali con colonna "Lo vuole?" (sì · +punti) al posto dei posti liberi; giocatori da chiamare col prezzo atteso di riparazione.
- Provato sulla lega di prova (Udinegre 2069): senza limite nessun "Rosa piena"; Varela atteso ~37 (FC Totem 38 crediti, +1,0), tu fino a 7 → Valuta; Hainaut atteso ~10 (lo vogliono 3, FC Totem +2,3), a te +0,3 → Lascia; Grandu: non serve a nessuno → atteso 1, Lascia. Con limite 30: SS Ucciolo, FC Totem e Team AS Turbo già oltre, non possono comprare.
- 7/12, segnalato da Iacopo: da battitore a volte uscivano giocatori già in altre rose. Non riprodotto con la lega di prova (700 estrazioni, anche subito dopo il ricaricamento), ma ora è bloccato ovunque: "Estrai il prossimo" esclude anche eventuali doppioni con stesso nome e squadra di un giocatore già preso; nella ricerca i giocatori già in rosa compaiono "già di X" e non si possono scegliere (anche tra gli obiettivi); `pick()` li rifiuta (`isOwned`).

## 7/12 pomeriggio: simulazione completa (5 svincoli a caso per squadra, +50 crediti, te battitore) e correzioni
- Test `tools/sim7b.js` (fuori dal repo): 90 estrazioni, 0 giocatori già in rosa, svincolati di oggi correttamente estraibili, nessun errore, nessun credito negativo.
- Corretto dopo la simulazione:
  - Valore per te: i crediti si dividono tra i posti della tua formazione che puoi migliorare, in proporzione ai punti a giornata; per ogni posto conta solo il migliore ancora da chiamare; tetto ~20 cr (su 500) per punto a giornata. Prima i crediti si tenevano per TUTTI i più forti (anche 5 attaccanti per un posto) e quasi tutto usciva "fino a 1".
  - Stesso posto: se resta da chiamare un altro che ti porta almeno l'80% dei punti, non oltre ~1,5× il suo prezzo atteso +2 ("Se sale oltre X, lascialo: per lo stesso posto resta da chiamare anche Y").
  - Rivale diretto: conta solo se per lui il giocatore è difficile da sostituire (nessuno dei 20 migliori svincolati dello stesso ruolo gli porta ≥ 80%). Prima si finiva a comprare 10 difensori inutili "per toglierli".
  - Guadagno ≤ 0 (formazione greedy) = non entra nei tuoi 11. Soglia "entra" +0,05.
  - Portieri: la regola "ne bastano 3" solo se non entra nei tuoi 11 (prima bloccava un portiere da +3,6 dopo aver svincolato i propri).
  - In riparazione niente "posti da riempire" (slotsLeft = 0): via "ti restano X cr per N posti" e il credito tenuto da parte.
  - Motivi in Base: in riparazione nell'ordine giusto (prima "entra nei tuoi 11").
  - Riquadro Ancora da chiamare: invece delle fasce statistiche dice se per te è il migliore del ruolo o chi ti porta di più.
  - Svincoli: la riga dei crediti mostra anche "+ N extra".
  - "Valuta: provaci" solo se il tuo massimo è almeno metà del prezzo atteso.

## 9/12: prova sul campo con gli amici, "Segnala un problema", analytics
- Iacopo propone di far provare il sito direttamente agli amici (futuri utenti). Niente tracciamento per IP (dato personale, GDPR): Cloudflare Web Analytics (gratis, senza cookie) da attivare nel progetto Pages (Workers & Pages → progetto → Web Analytics → Enable; parte dal deployment successivo).
- Tasto "Segnala un problema" nell'intestazione dell'app (non nella landing; "Segnala" sul telefono): testo libero + dati tecnici facoltativi (versione, fase, modalità, Base/Pro, pagina, crediti, rosa, limite, giocatore sullo schermo con consiglio e motivi, schermo e browser; niente nomi delle squadre). Invio via WhatsApp (`FEEDBACK_WA`, solo cifre con prefisso) o email (`FEEDBACK_EMAIL`): finché sono vuoti resta solo "Copia il testo". `APP_VERSION` da aggiornare a ogni rilascio.
- Mercato di riparazione Serie A 2026/27 (FIGC): dal 2 gennaio al 1° febbraio 2027 ore 20. Le aste di riparazione saranno quasi tutte dopo il 1° febbraio, a prova Sportmonks finita (16/12).
- Piano dati per gennaio (deciso da Iacopo il 9/12): riattivare l'abbonamento mensile Sportmonks Starter a fine gennaio, poco prima della chiusura del mercato; il 2 febbraio riscaricare tutto (statistiche e rendimenti aggiornati, squadre dopo il mercato) dal suo PC con scripts/scarica_sportmonks.py, aggiornare il listone Fantacalcio, rigenerare giocatori.csv e rifare il deployment. Da gestire: i nuovi arrivati dall'estero non hanno statistiche di Serie A.
