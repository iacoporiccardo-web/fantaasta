# FantaAsta AI

Web app che assiste il fantallenatore prima e durante l'asta del fantacalcio (Classic e Mantra).
Specifiche complete: https://claude.ai/artifact/UhjsUVuc8JhdRa6yi4ieQx

## Stato attuale (prototipo v0.1)
- `index.html`: app in un solo file, HTML/CSS/JS senza dipendenze. Stato salvato in localStorage.
- Tre step: 1 Lega (modalità, formato, tipo d'asta, partecipanti, crediti, rosa, nomi), 2 Strategia (modulo, budget per reparto, obiettivi con alternative simili e abbinamenti, piano d'asta), 3 Asta live (split view: ricerca con autocompletamento + consiglio a sinistra, rosa/avversari/andamento a destra).
- Motore `evaluate(p)`: prezzo atteso = valore base × scala crediti/partecipanti × trend dei prezzi; prezzo massimo aggiustato per obiettivi, titolarità rispetto al modulo, fase d'asta (titolare economico a fine asta), scarsità del livello, crediti residui, budget di reparto e puntata massima (1 cr per posto vuoto).
- Dati: ~130 giocatori di ESEMPIO, non verificati per la stagione 2026/27.

## Prossimi passi
1. Fonte dati reale con licenza adeguata (verificare uso commerciale).
2. Vincoli di ruolo Mantra.
3. Riconoscimento vocale del giocatore chiamato.
4. Pagamento, landing page, slide di presentazione.
