# Stasera: dati veri da Sportmonks

Cosa fai tu (Iacopo), in ordine. Tempo stimato: 30–45 minuti.

## 1. Attiva la prova gratuita Sportmonks (5 min)
1. Vai su my.sportmonks.com, accedi o registrati con lo stesso indirizzo con cui hai scritto a Sportmonks (così la loro risposta resta collegata al tuo account).
2. Scegli il piano **Starter** con la lega **Serie A** e avvia la prova di 14 giorni (chiede la carta).
3. Segna in calendario il giorno 12 della prova: lì decidi se tenerlo (29 € + IVA al mese) o annullare.
4. Nel pannello, sezione **API / Tokens**, crea un token. Copialo: serve al punto 3.
   Non incollarlo in chat con nessuno e non metterlo in file che vanno su GitHub.

## 2. Apri il progetto in Claude Code (5 min)
1. Apri Claude Code sul computer (app desktop o terminale).
2. Crea o scegli una cartella, per esempio Documenti/fantaasta, e scrivi a Claude Code:

   > Clona https://github.com/iacoporiccardo-web/fantaasta in questa cartella e leggi CLAUDE.md e istruzioni/stasera-sportmonks.md. Poi aspetta il token.

## 3. Salva il token in modo sicuro (2 min)
Scrivi a Claude Code:

> Crea un file .env nella cartella del progetto con SPORTMONKS_TOKEN=<incolla qui il token>. Controlla che .env sia in .gitignore e non venga mai committato.

## 4. Fai scaricare i dati (20–30 min, lavora Claude Code)
Incolla questo messaggio così com'è:

---
Scrivi ed esegui `scripts/scarica_sportmonks.py` (Python, solo libreria standard o `requests`).

Regole:
- Legge il token da `.env` / variabile `SPORTMONKS_TOKEN`. Mai stampare il token, mai scriverlo nel codice.
- Usa l'API Football v3 di Sportmonks (leggi la documentazione ufficiale prima di scrivere le chiamate). Serie A = league id 384: verificalo con una chiamata.
- Stagioni: 2024/25, 2025/26 e la stagione in corso 2026/27.
- Salva le risposte grezze in `dati/sportmonks/` (cache locale, già in .gitignore) così non rifacciamo chiamate inutili. Rispetta i limiti di chiamate del piano: rallenta e riprova sugli errori 429.
- Output: `dati/giocatori.csv` con separatore `;`, decimali con la virgola, stesse colonne di `dati/modello-dati-giocatori.csv` (una riga per giocatore e stagione). Riempi tutto quello che Sportmonks fornisce (presenze, minuti, gol, assist, cartellini, rigori, gol subiti, porte inviolate, parate, contrasti, intercetti, passaggi, passaggi chiave, dribbling, tiri, xG se presente, rating medio in `media_voto`).
- `ruolo` P/D/C/A dalla posizione Sportmonks (Goalkeeper/Defender/Midfielder/Attacker). `ruoli_mantra` lascialo vuoto se non ricavabile.
- `fantamedia`: Sportmonks non ha i voti dei giornali. Calcola un nostro voto per partita = rating Sportmonks riportato sulla scala 4–8 (proposta: voto = 6 + (rating − 6,6) × 0,9, arrotondato a 0,5) più bonus/malus classici (gol +3, assist +1, ammonizione −0,5, espulsione −1, rigore sbagliato −3, rigore parato +3, gol subito −1 per i portieri, autogol −2). Media sulle partite giocate con almeno 1 minuto. Scrivi la formula in testa allo script, così la tariamo.
- `titolarita`: % di partite da titolare sulla stagione in corso.
- `giudizio_giornali` vuoto.
- Alla fine stampa: numero giocatori per ruolo, 10 giocatori con fantamedia più alta, e controlla Svilar, Dimarco, McTominay, Lautaro, Malen confrontandoli con i valori della riga di esempio.

Non fare commit di `dati/giocatori.csv` né della cartella `dati/sportmonks/`.
---

## 5. Carica i dati nell'app (2 min)
1. Apri l'app con `#admin` in fondo all'indirizzo.
2. In Lega, riquadro Dati, carica `dati/giocatori.csv`.
3. Mandami in chat il riepilogo che ha stampato Claude Code e uno screenshot della card di Malen: tariamo insieme la formula del voto.
