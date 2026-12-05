"""Scarica i dati della Serie A da Sportmonks (API Football v3) e crea dati/giocatori.csv.

Uso:  python scripts/scarica_sportmonks.py            (usa la cache in dati/sportmonks/)
      python scripts/scarica_sportmonks.py --aggiorna (riscarica l'elenco partite della stagione in corso)

Token: SPORTMONKS_TOKEN da variabile d'ambiente o da .env nella cartella del progetto.
Il token non viene mai stampato né salvato altrove.

==========================================================================================
FORMULA DEL VOTO (da tarare)
------------------------------------------------------------------------------------------
Sportmonks non ha i voti dei giornali: costruiamo un nostro voto per partita.

  voto_base = arrotonda_a_0,5( 6 + K * (rating_sportmonks - media_ruolo_stagione) )
              media_ruolo_stagione = media dei rating Sportmonks del ruolo (P/D/C/A) in quella stagione,
              sulle presenze con rating -> il voto medio di ogni ruolo è 6, come sui giornali.
              K tarato su REAL (fantacalcio.it) provando K_PROVA; limitato tra VOTO_MIN e VOTO_MAX (4 e 8).
  Senza rating (spezzoni brevi): SENZA VOTO, non conta né come presenza né nella media,
              salvo bonus/malus (gol, assist, cartellino, autogol, rigori, gol subito) -> voto_base 6.

  fantavoto = voto_base
              + 3 per gol (rigori compresi)          + 1 per assist
              - 0,5 per ammonizione                  - 1 per espulsione (anche doppio giallo)
              - 3 per rigore sbagliato               + 3 per rigore parato
              - 1 per gol subito (solo portieri)     - 2 per autogol

  fantamedia = media dei fantavoti nelle partite con almeno 1 minuto giocato.
  media_voto = media del voto_base (senza bonus), scala dei giornali.
  rating_sportmonks = media del rating grezzo (colonna extra, l'app la ignora: serve per i controlli).
NB: il rating Sportmonks tiene già conto di gol e assist, quindi i bonus si sommano a un voto
che li ha già in parte premiati: è uno dei punti da tarare.
==========================================================================================
"""
import collections
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# ---- parametri della formula -------------------------------------------------------------
K_PROVA = [0.8, 0.9, 1.0]
VOTO_MIN, VOTO_MAX = 4.0, 8.0
VOTO_SENZA_RATING = 6.0  # solo per spezzoni senza rating ma con bonus/malus
# FM vera 2026/27 dopo 13 giornate (fantacalcio.it, oggetto REAL in index.html): cognome Sportmonks -> FM
REAL_FM = {"Svilar": 5.86, "Dimarco": 6.33, "McTominay": 6.95, "Martínez": 9.08}
REAL_PRES = {"Svilar": 7, "Dimarco": 13, "McTominay": 10, "Martínez": 6}
REAL_MV = {"Svilar": 6.43, "Dimarco": 6.17, "McTominay": 6.05, "Martínez": 6.75}
REAL_NOME = {"Martínez": "Lautaro"}  # per distinguere Lautaro dagli altri Martínez
BONUS = {"gol": 3, "assist": 1, "amm": -0.5, "esp": -1, "rig_sbagliato": -3,
         "rig_parato": 3, "gol_subito_por": -1, "autogol": -2}

# ---- configurazione ----------------------------------------------------------------------
LEAGUE_ID = 384  # Serie A (verificato con /leagues il 2/12/2026)
STAGIONI = {"2024/25": "2024/2025", "2025/26": "2025/2026", "2026/27": "2026/2027"}
IN_CORSO = "2026/27"
BATCH = 25  # partite per chiamata a fixtures/multi
INCLUDE = "participants;lineups.details.type;lineups.player;events.type"
BASE = "https://api.sportmonks.com/v3/football/"
FINITA = 5  # state_id FT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "dati", "sportmonks")
OUT = os.path.join(ROOT, "dati", "giocatori.csv")
MODELLO = os.path.join(ROOT, "dati", "modello-dati-giocatori.csv")

RUOLO = {24: "P", 25: "D", 26: "C", 27: "A"}
NOMI_SQUADRE = {"AC Milan": "Milan", "AS Roma": "Roma", "SSC Napoli": "Napoli", "FC Internazionale": "Inter",
                "Internazionale": "Inter", "Inter Milan": "Inter", "SS Lazio": "Lazio", "Juventus FC": "Juventus",
                "ACF Fiorentina": "Fiorentina", "Atalanta BC": "Atalanta", "Bologna FC 1909": "Bologna",
                "Torino FC": "Torino", "Genoa CFC": "Genoa", "Hellas Verona": "Verona", "Udinese Calcio": "Udinese",
                "US Lecce": "Lecce", "Cagliari Calcio": "Cagliari", "Parma Calcio 1913": "Parma",
                "Como 1907": "Como", "US Sassuolo": "Sassuolo", "AC Monza": "Monza", "Empoli FC": "Empoli",
                "Venezia FC": "Venezia", "AC Pisa 1909": "Pisa", "US Cremonese": "Cremonese",
                "Frosinone Calcio": "Frosinone", "Palermo FC": "Palermo", "Spezia Calcio": "Spezia"}


# ---- token e chiamate --------------------------------------------------------------------
def leggi_token():
    tok = os.environ.get("SPORTMONKS_TOKEN", "").strip()
    env = os.path.join(ROOT, ".env")
    if not tok and os.path.exists(env):
        for line in open(env, encoding="utf-8-sig"):
            if line.strip().startswith("SPORTMONKS_TOKEN"):
                tok = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not tok or tok == "INCOLLA_QUI":
        sys.exit("Token mancante: imposta SPORTMONKS_TOKEN nel file .env")
    return tok


TOKEN = None
CHIAMATE = 0


def api(path, params=None):
    """GET con ritentativi su 429/5xx. Il token va nell'intestazione, mai nell'URL."""
    global CHIAMATE
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    for tentativo in range(6):
        req = urllib.request.Request(url, headers={"Authorization": TOKEN, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                CHIAMATE += 1
                data = json.loads(r.read().decode("utf-8"))
            rl = data.get("rate_limit") or {}
            if rl.get("remaining") is not None and rl["remaining"] < 20:
                attesa = min(int(rl.get("resets_in_seconds", 60)) + 5, 3700)
                print(f"  quasi al limite di chiamate ({rl['remaining']} rimaste): attendo {attesa}s")
                time.sleep(attesa)
            return data
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                attesa = 30 * (tentativo + 1)
                print(f"  HTTP {e.code}: riprovo tra {attesa}s")
                time.sleep(attesa)
                continue
            corpo = e.read().decode("utf-8", "replace")[:500]
            sys.exit(f"Errore HTTP {e.code} su {path}: {corpo}")
        except urllib.error.URLError as e:
            print(f"  errore di rete ({e.reason}): riprovo tra 15s")
            time.sleep(15)
    sys.exit(f"Troppi errori su {path}")


def cache_json(nome, fn, rifai=False):
    p = os.path.join(CACHE, nome)
    if os.path.exists(p) and not rifai:
        return json.load(open(p, encoding="utf-8"))
    d = fn()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return d


# ---- scaricamento ------------------------------------------------------------------------
def id_stagioni():
    d = cache_json("leagues_384.json", lambda: api(f"leagues/{LEAGUE_ID}", {"include": "seasons"}))
    assert d["data"]["name"] == "Serie A", d["data"]["name"]
    per_nome = {s["name"]: s["id"] for s in d["data"]["seasons"]}
    return {k: per_nome[v] for k, v in STAGIONI.items()}


def partite_stagione(stag, sid, aggiorna):
    rifai = aggiorna and stag == IN_CORSO
    d = cache_json(f"season_{sid}.json", lambda: api(f"seasons/{sid}", {"include": "fixtures"}), rifai)
    return [f["id"] for f in d["data"]["fixtures"] if f.get("state_id") == FINITA]


def scarica_partite(ids):
    cart = os.path.join(CACHE, "fixtures")
    os.makedirs(cart, exist_ok=True)
    mancanti = [i for i in ids if not os.path.exists(os.path.join(cart, f"{i}.json"))]
    for k in range(0, len(mancanti), BATCH):
        blocco = mancanti[k:k + BATCH]
        print(f"  partite {k + 1}-{k + len(blocco)} di {len(mancanti)} da scaricare")
        d = api("fixtures/multi/" + ",".join(map(str, blocco)), {"include": INCLUDE})
        for f in d["data"]:
            json.dump(f, open(os.path.join(cart, f"{f['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return [json.load(open(os.path.join(cart, f"{i}.json"), encoding="utf-8")) for i in ids
            if os.path.exists(os.path.join(cart, f"{i}.json"))]


# ---- elaborazione ------------------------------------------------------------------------
def arrot05(x):
    return round(x * 2) / 2


def voto_base(rating, media, k):
    if rating is None:
        return VOTO_SENZA_RATING
    return max(VOTO_MIN, min(VOTO_MAX, arrot05(6 + k * (rating - media))))


STAT = {  # developer_name Sportmonks -> nostra chiave (somme di stagione)
    "MINUTES_PLAYED": "min", "GOALS": "gol", "ASSISTS": "assist", "YELLOWCARDS": "amm",
    "REDCARDS": "rosso", "YELLOWRED_CARDS": "giallorosso", "PENALTIES_SCORED": "rig_segnati",
    "PENALTIES_MISSED": "rig_sbagliati", "PENALTIES_MISSES": "rig_sbagliati", "PENALTIES_SAVED": "rig_parati", "OWN_GOALS": "autogol",
    "SAVES": "parate", "SAVES_INSIDE_BOX": "parate_in_area", "TACKLES": "contrasti",
    "INTERCEPTIONS": "intercetti", "CLEARANCES": "respinte", "DUELS_WON": "duelli_vinti",
    "TOTAL_DUELS": "duelli", "AERIALS_WON": "duelli_aerei_vinti", "PASSES": "passaggi",
    "ACCURATE_PASSES": "passaggi_precisi", "KEY_PASSES": "passaggi_chiave",
    "BIG_CHANCES_CREATED": "grandi_occasioni_create", "BIG_CHANCES_MISSED": "grandi_occasioni_sprecate",
    "SUCCESSFUL_DRIBBLES": "dribbling_riusciti", "SHOTS_TOTAL": "tiri", "SHOTS_ON_TARGET": "tiri_in_porta",
    "EXPECTED_GOALS": "xg", "ERROR_LEAD_TO_GOAL": "errori_gol", "GOALKEEPER_GOALS_CONCEDED": "gs_por",
    "GOALS_CONCEDED": "gs_campo",
}
EVENTI = {"OWNGOAL": "autogol", "MISSED_PENALTY": "rig_sbagliati", "REDCARD": "rosso",
          "YELLOWREDCARD": "giallorosso"}


def nome_squadra(n):
    return NOMI_SQUADRE.get(n, n)


def raccogli(stag, partite, PRES, info, team_gare):
    """Passo 1: una voce per ogni giocatore con almeno 1 minuto in una partita."""
    for f in partite:
        squadre = {p["id"]: nome_squadra(p["name"]) for p in f.get("participants", [])}
        data = f.get("starting_at") or ""
        for tid in squadre:
            team_gare[(stag, tid)] += 1
            TEAM_FX[(stag, tid)].append((data, f["id"]))
        ev = collections.Counter()
        for e in f.get("events") or []:
            dn = (e.get("type") or {}).get("developer_name")
            if dn in EVENTI and e.get("player_id"):
                ev[(e["player_id"], EVENTI[dn])] += 1
        for l in f.get("lineups") or []:
            pid = l.get("player_id")
            if not pid:
                continue
            pl = l.get("player") or {}
            if l.get("team_id"):  # in distinta, anche in panchina
                k = (stag, pid, l["team_id"])
                VISTO[k] = min(VISTO.get(k, data), data)
            old = info.get(pid)
            if old is None or data >= old["data"]:
                info[pid] = {"data": data, "nome": pl.get("display_name") or l.get("player_name"),
                             "cognome": pl.get("lastname") or "", "comune": pl.get("common_name") or "",
                             "pos": pl.get("position_id") or l.get("position_id"),
                             "nascita": pl.get("date_of_birth") or (old or {}).get("nascita")}
            if stag == IN_CORSO:
                info[pid]["in_corso"] = True
            s = {}
            rating = None
            for det in l.get("details") or []:
                dn = (det.get("type") or {}).get("developer_name")
                v = (det.get("data") or {}).get("value")
                if dn == "RATING":
                    rating = v
                elif dn in STAT and isinstance(v, (int, float)) and not isinstance(v, bool):
                    s[STAT[dn]] = v
            for (p, k), n in ev.items():
                if p == pid:
                    s[k] = max(s.get(k, 0), n)
            if s.get("min", 0) < 1:
                continue
            PRES.append({"stag": stag, "pid": pid, "fid": f["id"], "team_id": l.get("team_id"), "data": data,
                         "squadra": squadre.get(l.get("team_id"), str(l.get("team_id"))),
                         "titolare": l.get("type_id") == 11, "rating": rating, "s": s})


TEAM_FX = collections.defaultdict(list)  # (stagione, squadra) -> [(data, id partita)] partite finite
VISTO = {}  # (stagione, giocatore, squadra) -> data della prima distinta con quella squadra


def disponibili(stag, pid):
    """Partite della sua squadra da quando è comparso in distinta con lei; se ha cambiato squadra
    in Serie A, ogni periodo finisce quando compare per la prima volta con la squadra successiva."""
    periodi = sorted((d, tid) for (s, p, tid), d in VISTO.items() if s == stag and p == pid)
    out = []
    for i, (inizio, tid) in enumerate(periodi):
        fine = periodi[i + 1][0] if i + 1 < len(periodi) else "9999"
        out += [(d, fid) for d, fid in TEAM_FX[(stag, tid)] if inizio <= d < fine]
    return sorted(out)


def eta(nascita, stag):
    """Età compiuta al 1° luglio dell'anno in cui inizia la stagione."""
    if not nascita:
        return ""
    a, m, g = map(int, nascita[:10].split("-"))
    anno = int(stag[:4])
    return anno - a - (1 if (m, g) > (7, 1) else 0)


def bonus_malus(p, ruolo):
    """Componenti di bonus/malus di una presenza (il ruolo serve per i gol subiti dei portieri)."""
    s = p["s"]
    esp = 1 if (s.get("rosso", 0) or s.get("giallorosso", 0)) else 0
    amm = 0 if s.get("giallorosso", 0) else s.get("amm", 0)
    gs = s.get("gs_por", s.get("gs_campo", 0)) if ruolo == "P" else 0
    tot = (BONUS["gol"] * s.get("gol", 0) + BONUS["assist"] * s.get("assist", 0) + BONUS["amm"] * amm
           + BONUS["esp"] * esp + BONUS["rig_sbagliato"] * s.get("rig_sbagliati", 0)
           + BONUS["rig_parato"] * s.get("rig_parati", 0) + BONUS["gol_subito_por"] * gs
           + BONUS["autogol"] * s.get("autogol", 0))
    ha = any(s.get(k, 0) for k in ("gol", "assist", "amm", "rosso", "giallorosso", "rig_sbagliati",
                                   "rig_parati", "autogol")) or gs > 0
    return tot, ha, esp, amm, gs


def medie_ruolo(PRES, info):
    acc = collections.defaultdict(list)
    for p in PRES:
        ruolo = RUOLO.get(info[p["pid"]]["pos"])
        if ruolo and p["rating"] is not None:
            acc[(p["stag"], ruolo)].append(p["rating"])
    return {k: sum(v) / len(v) for k, v in acc.items()}


def nuovo():
    return {"pres": 0, "tit": 0, "fv": [], "vb": [], "rating": [], "tot": collections.Counter(), "squadre": {},
            "esp": 0, "amm_v": 0, "gs": 0, "cs": 0, "sv": 0, "voti": {}}


def aggrega(PRES, info, medie, k):
    """Passo 2: somme di stagione e fantavoti con un dato K."""
    G = collections.defaultdict(nuovo)
    for p in sorted(PRES, key=lambda p: p["data"]):
        pid, s = p["pid"], p["s"]
        ruolo = RUOLO.get(info[pid]["pos"])
        if not ruolo:
            continue
        bm, ha_bm, esp, amm, gs = bonus_malus(p, ruolo)
        g = G[(p["stag"], pid)]
        if p["rating"] is None and not ha_bm:
            g["sv"] += 1  # senza voto: non è presenza, non entra nella media né nelle somme
            continue
        vb = voto_base(p["rating"], medie.get((p["stag"], ruolo), 6.6), k)
        g["squadre"][p["squadra"]] = p["data"]
        g["team_id"] = p["team_id"] or g.get("team_id")
        g["pres"] += 1
        g["tit"] += 1 if p["titolare"] else 0
        for key, v in s.items():
            g["tot"][key] += v
        g["vb"].append(vb)
        g["fv"].append(vb + bm)
        g["voti"][p["fid"]] = vb + bm
        g["esp"] += esp
        g["amm_v"] += amm
        g["gs"] += gs
        if ruolo == "P" and gs == 0 and s.get("min", 0) >= 60:
            g["cs"] += 1
        if p["rating"] is not None:
            g["rating"].append(p["rating"])
    return G


def cerca_real(G, info, cognome):
    for (stag, pid), g in G.items():
        i = info[pid]
        if stag == IN_CORSO and i["cognome"] == cognome and REAL_NOME.get(cognome, "") in i["nome"]:
            return g
    return None


def num(x, dec=2):
    if x is None or x == "":
        return ""
    if isinstance(x, float):
        x = round(x, dec)
        if x == int(x):
            x = int(x)
    return str(x).replace(".", ",")


def pct(a, b):
    return a / b * 100 if b else None


def main():
    global TOKEN
    aggiorna = "--aggiorna" in sys.argv
    TOKEN = leggi_token()
    os.makedirs(CACHE, exist_ok=True)
    sids = id_stagioni()
    print("Stagioni:", sids)

    PRES, info, team_gare = [], {}, collections.Counter()
    for stag, sid in sids.items():
        ids = partite_stagione(stag, sid, aggiorna)
        print(f"{stag}: {len(ids)} partite finite")
        partite = scarica_partite(ids)
        raccogli(stag, partite, PRES, info, team_gare)
    print(f"Chiamate API fatte in questa esecuzione: {CHIAMATE}")

    medie = medie_ruolo(PRES, info)
    print("\nRating Sportmonks medio per ruolo e stagione (diventa voto 6):")
    for stag in STAGIONI:
        print(f"  {stag}: " + "  ".join(f"{r} {medie[(stag, r)]:.2f}" for r in "PDCA" if (stag, r) in medie))

    # ---- taratura di K su REAL --------------------------------------------------------------
    print("\nTaratura K (FM 2026/27 nostra vs vera, fantacalcio.it dopo 13 giornate):")
    print(f"  {'K':<5}" + "".join(f"{c:>12}" for c in REAL_FM) + f"{'errore medio':>15}")
    print(f"  {'vera':<5}" + "".join(f"{v:>12.2f}" for v in REAL_FM.values()))
    errori = {}
    for k in K_PROVA:
        Gk = aggrega(PRES, info, medie, k)
        fms = {c: (lambda g: sum(g["fv"]) / len(g["fv"]) if g and g["fv"] else None)(cerca_real(Gk, info, c))
               for c in REAL_FM}
        errori[k] = sum(abs(fms[c] - REAL_FM[c]) for c in REAL_FM) / len(REAL_FM)
        print(f"  {k:<5}" + "".join(f"{fms[c]:>12.2f}" for c in REAL_FM) + f"{errori[k]:>15.3f}")
    K = min(errori, key=errori.get)
    print(f"  -> scelto K = {K}")
    G = aggrega(PRES, info, medie, K)

    # nomi univoci: display_name, e se due giocatori diversi hanno lo stesso nome aggiungo la squadra
    attivi = {pid for pid, i in info.items() if i.get("in_corso")}
    conta = collections.Counter(info[p]["nome"] for p in attivi)

    # rigorista: per ogni squadra attuale, chi ha calciato più rigori tra stagione in corso e precedente
    prec = list(STAGIONI)[list(STAGIONI).index(IN_CORSO) - 1]
    calciati = collections.Counter()
    for (stag, pid), g in G.items():
        if stag in (IN_CORSO, prec):
            calciati[pid] += g["tot"]["rig_segnati"] + g["tot"]["rig_sbagliati"]
    rig_team = {}
    for (stag, pid), g in G.items():
        if stag != IN_CORSO or not calciati[pid]:
            continue
        best, chi = rig_team.get(g["team_id"], (0, set()))
        if calciati[pid] > best:
            rig_team[g["team_id"]] = (calciati[pid], {pid})
        elif calciati[pid] == best:
            chi.add(pid)
    rigoristi = set().union(*[c for _, c in rig_team.values()]) if rig_team else set()

    colonne = open(MODELLO, encoding="utf-8-sig").readline().strip().split(";") + [
        "partite_disponibili", "fm_ultime5", "presenze_ultime5", "eta", "rating_sportmonks"]
    righe = []
    for (stag, pid), g in G.items():
        if pid not in attivi or not g["fv"]:
            continue
        i = info[pid]
        ruolo = RUOLO.get(i["pos"])
        if not ruolo:
            continue
        nome = i["nome"]
        squadra = max(g["squadre"], key=g["squadre"].get)
        if conta[nome] > 1:
            ult = G.get((IN_CORSO, pid))
            nome = f"{nome} ({max(ult['squadre'], key=ult['squadre'].get) if ult and ult['squadre'] else squadra})"
        t = g["tot"]
        r = {c: "" for c in colonne}
        r.update({
            "nome": nome, "squadra": squadra, "ruolo": ruolo, "stagione": stag, "presenze": g["pres"],
            "fantamedia": num(sum(g["fv"]) / len(g["fv"])),
            "titolarita": num(round(g["tit"] / team_gare[(stag, g["team_id"])] * 100)) if stag == IN_CORSO and team_gare[(stag, g["team_id"])] else "",
            "rigorista": "si" if pid in rigoristi else "no", "minuti": int(t["min"]),
            "gol": int(t["gol"]), "assist": int(t["assist"]), "ammonizioni": g["amm_v"], "espulsioni": g["esp"],
            "rigori_segnati": int(t["rig_segnati"]), "rigori_sbagliati": int(t["rig_sbagliati"]),
            "media_voto": num(sum(g["vb"]) / len(g["vb"])),
            "rating_sportmonks": num(sum(g["rating"]) / len(g["rating"])) if g["rating"] else "",
            "contrasti": int(t["contrasti"]), "intercetti": int(t["intercetti"]), "respinte": int(t["respinte"]),
            "duelli_vinti_pct": num(pct(t["duelli_vinti"], t["duelli"])),
            "duelli_aerei_vinti": int(t["duelli_aerei_vinti"]), "passaggi": int(t["passaggi"]),
            "passaggi_precisi_pct": num(pct(t["passaggi_precisi"], t["passaggi"])),
            "passaggi_chiave": int(t["passaggi_chiave"]),
            "grandi_occasioni_create": int(t["grandi_occasioni_create"]),
            "grandi_occasioni_sprecate": int(t["grandi_occasioni_sprecate"]),
            "dribbling_riusciti": int(t["dribbling_riusciti"]), "tiri": int(t["tiri"]),
            "tiri_in_porta_pct": num(pct(t["tiri_in_porta"], t["tiri"])),
            "xg": num(t["xg"]) if "xg" in t else "", "errori_gol": int(t["errori_gol"]),
        })
        if ruolo == "P":
            r.update({"gol_subiti": g["gs"], "porte_inviolate": g["cs"], "rigori_parati": int(t["rig_parati"]),
                      "parate": int(t["parate"]), "parate_in_area": int(t["parate_in_area"])})
        disp = disponibili(stag, pid)
        ult5 = [g["voti"][fid] for _, fid in disp[-5:] if fid in g["voti"]]
        r.update({"partite_disponibili": len(disp), "presenze_ultime5": len(ult5),
                  "fm_ultime5": num(sum(ult5) / len(ult5)) if ult5 else "", "eta": eta(i.get("nascita"), stag)})
        r["_pid"] = pid
        r["_cognome"] = i["cognome"]
        r["_fm"] = sum(g["fv"]) / len(g["fv"])
        righe.append(r)

    righe.sort(key=lambda r: ("PDCA".index(r["ruolo"]), r["nome"], r["stagione"]))
    with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";", lineterminator="\n")
        w.writerow(colonne)
        for r in righe:
            w.writerow([r[c] for c in colonne])

    # ---- riepilogo -----------------------------------------------------------------------
    corr = [r for r in righe if r["stagione"] == IN_CORSO]
    print(f"\nScritto {os.path.relpath(OUT, ROOT)}: {len(righe)} righe, {len({r['_pid'] for r in righe})} giocatori "
          f"(solo chi è comparso in distinta nel {IN_CORSO})")
    sv = sum(g["sv"] for g in G.values())
    con_bm = sum(1 for p in PRES if p["rating"] is None) - sv
    print(f"Spezzoni senza rating: {sv} senza voto (esclusi), {con_bm} con bonus/malus (voto 6 + bonus/malus)")
    vb_ruolo = collections.defaultdict(list)
    for (stag, pid), g in G.items():
        if stag == IN_CORSO:
            vb_ruolo[RUOLO.get(info[pid]["pos"])] += g["vb"]
    print(f"Voto base medio {IN_CORSO} per ruolo (atteso ~6): " +
          "  ".join(f"{r} {sum(vb_ruolo[r]) / len(vb_ruolo[r]):.2f}" for r in "PDCA" if vb_ruolo[r]))
    print("Rigoristi:", ", ".join(sorted(r["nome"] for r in corr if r["rigorista"] == "si")))
    print("Squadre trovate:", ", ".join(sorted({r["squadra"] for r in corr})))
    print(f"\nGiocatori per ruolo con presenze nel {IN_CORSO}:",
          dict(collections.Counter(r["ruolo"] for r in corr)))
    print(f"Giocatori per ruolo nel file (tutte le stagioni):",
          dict(collections.Counter(RUOLO.get(info[p]["pos"]) for p in {r["_pid"] for r in righe})))
    print(f"\nTop 10 fantamedia {IN_CORSO} (almeno 5 presenze):")
    for r in sorted([r for r in corr if r["presenze"] >= 5], key=lambda r: -r["_fm"])[:10]:
        print(f"  {r['nome']:<28} {r['squadra']:<11} {r['ruolo']}  FM {r['fantamedia']:>5}  pres {r['presenze']:>2}  "
              f"gol {r['gol']} ass {r['assist']}  MV {r['media_voto']}  rating {r['rating_sportmonks']}")

    print(f"\nControllo {IN_CORSO} contro fantacalcio.it (REAL), K = {K}:")
    print(f"  {'giocatore':<20}{'pres':>9}{'MV':>13}{'FM':>13}   gol/ass o PI/GS   rating SM  tit%  rig")
    for cog in list(REAL_FM) + ["Malen"]:
        r = next((r for r in corr if r["_cognome"] == cog and REAL_NOME.get(cog, "") in r["nome"]), None)
        if not r:
            print(f"  {cog:<20} NON TROVATO")
            continue
        extra = (f"PI {r['porte_inviolate']} GS {r['gol_subiti']}" if r["ruolo"] == "P" else f"{r['gol']} + {r['assist']}")
        vp, vmv, vfm = REAL_PRES.get(cog, "?"), REAL_MV.get(cog), REAL_FM.get(cog)
        print(f"  {r['nome']:<20}{str(r['presenze']) + ' / ' + str(vp):>9}"
              f"{r['media_voto'] + ' / ' + (num(vmv) if vmv else '?'):>13}"
              f"{r['fantamedia'] + ' / ' + (num(vfm) if vfm else '?'):>13}   {extra:<17} {r['rating_sportmonks']:>8}"
              f"  {r['titolarita']:>4}  {r['rigorista']}")
    print("  (nostro / vero)")

    print("\nNuove colonne:")
    print(f"  {'giocatore':<20}{'stagione':>9}{'squadra':>12}{'pres':>6}{'disp':>6}{'FM':>7}{'FM ult5':>9}{'pres ult5':>11}{'età':>5}")
    for nome in ["Donyell Malen", "Lautaro Martínez", "Gustavo Varela", "Federico Dimarco", "Mile Svilar"]:
        for r in sorted((r for r in righe if r["nome"] == nome), key=lambda r: r["stagione"]):
            print(f"  {r['nome']:<20}{r['stagione']:>9}{r['squadra']:>12}{r['presenze']:>6}{r['partite_disponibili']:>6}"
                  f"{r['fantamedia']:>7}{r['fm_ultime5'] or '-':>9}{r['presenze_ultime5']:>11}{r['eta']:>5}")


if __name__ == "__main__":
    main()
