#!/usr/bin/env python3
"""Controlla cosa dà Sportmonks sulle formazioni della prossima giornata di Serie A, con il piano attuale.

Cosa verifica:
  1. le formazioni previste automatiche ("predictedLineups"), incluse anche nel piano Starter;
  2. infortuni e squalifiche ("sidelined");
  3. le formazioni attese premium ("expectedLineups"): ci aspettiamo che NON ci siano (add-on da 199 €/mese).

Uso (dalla cartella del progetto):
    python scripts/controlla_formazioni.py            # partite dei prossimi 10 giorni
    python scripts/controlla_formazioni.py 14         # partite dei prossimi 14 giorni

Il token si legge da .env (SPORTMONKS_TOKEN=...) o dalla variabile d'ambiente. Non viene mai stampato.
Le risposte grezze finiscono in dati/sportmonks/ (fuori da GitHub). A video esce solo un riepilogo da incollare in chat.
Solo libreria standard di Python.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://api.sportmonks.com/v3/football"
SERIE_A = 384
TIT_PREVISTI = 111384  # titolare nelle formazioni previste (le ufficiali usano 11): verificato da Claude Code il 5/12
TITOLARI = {11, TIT_PREVISTI}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dati", "sportmonks")


def token():
    t = os.environ.get("SPORTMONKS_TOKEN", "").strip()
    env = os.path.join(ROOT, ".env")
    if not t and os.path.exists(env):
        for line in open(env, encoding="utf-8"):
            if line.strip().startswith("SPORTMONKS_TOKEN="):
                t = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not t:
        sys.exit("Manca il token: metti SPORTMONKS_TOKEN=... nel file .env della cartella del progetto.")
    return t


TOKEN = token()


def get(path, params=None):
    """Chiamata all'API. Restituisce (codice, json). Il token va nell'intestazione, non nell'indirizzo."""
    q = urllib.parse.urlencode(params or {})
    url = f"{BASE}/{path}" + (f"?{q}" if q else "")
    for tent in range(4):
        req = urllib.request.Request(url, headers={"Authorization": TOKEN, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429 and tent < 3:
                time.sleep(5 * (tent + 1))
                continue
            try:
                return e.code, json.loads(body)
            except ValueError:
                return e.code, {"message": body[:300]}
        except urllib.error.URLError as e:
            if tent < 3:
                time.sleep(3)
                continue
            sys.exit(f"Rete non raggiungibile: {e.reason}")
    return 0, {}


def msg(js):
    return (js or {}).get("message") or (js or {}).get("error") or ""


def nome(p):
    if not isinstance(p, dict):
        return "?"
    pl = p.get("player") if isinstance(p.get("player"), dict) else {}
    return p.get("player_name") or pl.get("display_name") or pl.get("common_name") or pl.get("name") or f"id {p.get('player_id')}"


def main():
    giorni = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    oggi = dt.date.today()
    fine = oggi + dt.timedelta(days=giorni)
    os.makedirs(OUT, exist_ok=True)
    R = []  # riepilogo da incollare in chat
    R.append(f"Controllo formazioni Sportmonks · {dt.datetime.now():%d/%m/%Y %H:%M} · partite dal {oggi:%d/%m} al {fine:%d/%m}")

    # 1. Partite di Serie A nel periodo
    fixtures, page = [], 1
    while True:
        code, js = get(f"fixtures/between/{oggi}/{fine}",
                       {"filters": f"fixtureLeagues:{SERIE_A}", "include": "participants", "per_page": 50, "page": page})
        if code != 200:
            sys.exit(f"Errore {code} nel leggere le partite: {msg(js)}")
        fixtures += js.get("data") or []
        if not (js.get("pagination") or {}).get("has_more"):
            break
        page += 1
    if not fixtures:
        sys.exit("Nessuna partita di Serie A nel periodo: prova con più giorni, per esempio 14.")
    fixtures.sort(key=lambda f: f.get("starting_at") or "")
    R.append(f"Partite di Serie A trovate: {len(fixtures)}")

    # 2. Quali "include" sono permessi dal piano (prova sulla prima partita)
    prova = fixtures[0]["id"]
    candidati = ["predictedLineups.player", "predictedLineups", "sidelined.sideline", "sidelined.player", "sidelined",
                 "expectedLineups", "metadata", "lineups"]
    ok = {}
    for inc in candidati:
        code, js = get(f"fixtures/{prova}", {"include": inc})
        ok[inc] = code == 200
        R.append(f"  include {inc:<26} {'OK' if code == 200 else f'NO ({code}) {msg(js)[:90]}'}")
        time.sleep(0.4)

    inc_pred = "predictedLineups.player" if ok.get("predictedLineups.player") else ("predictedLineups" if ok.get("predictedLineups") else None)
    inc_side = next((i for i in ["sidelined.sideline", "sidelined"] if ok.get(i)), None)
    includes = ["participants"] + [i for i in [inc_pred, inc_side, "sidelined.player" if ok.get("sidelined.player") else None,
                                              "expectedLineups" if ok.get("expectedLineups") else None,
                                              "metadata" if ok.get("metadata") else None] if i]

    # 3. Dettaglio partita per partita
    grezzo, con_prev = [], 0
    for f in fixtures:
        code, js = get(f"fixtures/{f['id']}", {"include": ";".join(includes)})
        time.sleep(0.4)
        if code != 200:
            R.append(f"\n{f.get('name')}: errore {code} {msg(js)[:80]}")
            continue
        d = js.get("data") or {}
        grezzo.append(d)
        squadre = {p["id"]: p.get("name") for p in d.get("participants") or []}
        inizio = (d.get("starting_at") or "")[:16]
        ore = ""
        try:
            k = dt.datetime.fromisoformat(d["starting_at"].replace(" ", "T"))
            ore = f" · mancano {round((k - dt.datetime.utcnow()).total_seconds() / 3600)} ore"
        except Exception:
            pass
        pred = d.get("predictedlineups") or d.get("predictedLineups") or []
        side = d.get("sidelined") or []
        exp = d.get("expectedlineups") or d.get("expectedLineups") or []
        if pred:
            con_prev += 1
        R.append(f"\n{d.get('name')} · {inizio} UTC{ore}")
        R.append(f"  formazioni previste: {len(pred)} giocatori" + (f" · premium: {len(exp)}" if exp else ""))
        for tid, tn in squadre.items():
            tit = [nome(p) for p in pred if p.get("team_id") == tid and p.get("type_id") in TITOLARI]
            pan = [nome(p) for p in pred if p.get("team_id") == tid and p.get("type_id") not in TITOLARI]
            if tit or pan:
                R.append(f"  {tn}: {', '.join(tit) or '-'}" + (f"  | panchina: {len(pan)}" if pan else ""))
        if side:
            fuori = []
            for s in side:
                sl = s.get("sideline") if isinstance(s.get("sideline"), dict) else {}
                chi = nome(s) if (s.get("player") or s.get("player_name")) else f"id {s.get('player_id') or sl.get('player_id')}"
                cat = sl.get("category") or sl.get("type_id") or s.get("type_id") or ""
                fuori.append(f"{chi}{f' ({cat})' if cat else ''}")
            R.append(f"  fuori per infortunio o squalifica: {', '.join(fuori[:12])}{' …' if len(fuori) > 12 else ''}")

    R.append(f"\nRIEPILOGO: formazioni previste presenti per {con_prev} partite su {len(fixtures)}.")
    R.append("Premium (expectedLineups): " + ("disponibili" if ok.get("expectedLineups") else "non incluse nel piano, come previsto"))

    nomefile = os.path.join(OUT, f"formazioni_previste_{dt.datetime.now():%Y%m%d_%H%M}.json")
    json.dump(grezzo, open(nomefile, "w", encoding="utf-8"), ensure_ascii=False)
    testo = "\n".join(R)
    open(os.path.join(OUT, "ultimo_controllo_formazioni.txt"), "w", encoding="utf-8").write(testo)
    print(testo)
    print(f"\nRisposte grezze salvate in {os.path.relpath(nomefile, ROOT)} (non vanno su GitHub).")


if __name__ == "__main__":
    main()
