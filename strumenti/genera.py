#!/usr/bin/env python3
"""Rigenera le parti calcolate dei file .md a partire da dati/.

Uso:
    python3 strumenti/genera.py           # riscrive i file
    python3 strumenti/genera.py --check   # non scrive; esce con 1 se qualcosa e' da rigenerare

Le parti generate stanno tra i marcatori
    <!-- GENERATO:nome:inizio -->  ...  <!-- GENERATO:nome:fine -->
e non vanno modificate a mano: si cambiano i dati e si rilancia lo script.
"""

import math
import os

import sys
from collections import OrderedDict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nutrizione import RADICE, Calcolatore, Macro, piano  # noqa: E402

AVVISO = ("<!-- Sezione generata da strumenti/genera.py a partire da dati/: "
          "non modificarla a mano, cambia i dati e rilancia lo script. -->")

ICONE_TIPO = {"riposo": "🔵", "allenamento": "🟢"}

ORDINE_CATEGORIE = OrderedDict([
    ("carne", "🍗 Carne e salumi"),
    ("pesce", "🐟 Pesce"),
    ("uova", "🥚 Uova"),
    ("latticini", "🥛 Latticini"),
    ("cereali", "🌾 Cereali, pane e pasta"),
    ("legumi", "🫘 Legumi e mais"),
    ("verdura", "🥗 Verdura"),
    ("frutta", "🍎 Frutta"),
    ("frutta_secca", "🥜 Frutta secca, semi e creme"),
    ("dispensa", "🫙 Dispensa (oli, salse, conserve)"),
    ("integratori", "💊 Integratori"),
])


def marcatori(nome):
    return ("<!-- GENERATO:%s:inizio -->" % nome, "<!-- GENERATO:%s:fine -->" % nome)


def sostituisci_blocco(testo, nome, contenuto, percorso):
    inizio, fine = marcatori(nome)
    if testo.count(inizio) != 1 or testo.count(fine) != 1:
        raise ValueError("%s: marcatori del blocco '%s' mancanti o duplicati" % (percorso, nome))
    a = testo.index(inizio) + len(inizio)
    b = testo.index(fine)
    return testo[:a] + "\n" + AVVISO + "\n" + contenuto.strip("\n") + "\n" + testo[b:]


def fmt_g(x):
    """Grammi per le tabelle: interi, oppure un decimale sotto i 10 g."""
    if abs(x - round(x)) < 1e-9 or x >= 10:
        return "%d" % int(round(x))
    return ("%.1f" % x).replace(".", ",")


def riga_macro(m):
    a = m.arrotondato()
    return "%d kcal · %dC · %dP · %dG" % (a["kcal"], a["c"], a["p"], a["g"])


# --- ricette --------------------------------------------------------------------

def tabella_ingredienti(calc, id_ricetta, variante):
    r = calc.ricette[id_ricetta]
    var = r["varianti"][variante]
    righe = ["| Ingrediente | Grammi | kcal | Carb. | Prot. | Grassi |",
             "|---|---:|---:|---:|---:|---:|"]
    for ing in var["ingredienti"]:
        m = calc.macro_ingrediente(ing)
        if "ricetta" in ing:
            nome = calc.ricette[ing["ricetta"]]["titolo"]
        else:
            nome = calc.alimenti[ing["id"]]["nome"]
        righe.append("| %s | %s | %d | %s | %s | %s |" % (
            nome, fmt_g(calc.grammi(ing)), round(m.kcal), fmt_g(m.c), fmt_g(m.p), fmt_g(m.g)))
    tot = calc.macro_variante(id_ricetta, variante)
    a = tot.arrotondato()
    righe.append("| **Totale** | | **%d** | **%d** | **%d** | **%d** |" % (a["kcal"], a["c"], a["p"], a["g"]))
    return "\n".join(righe)


def blocco_macro_file(calc, percorso_file):
    ids = [k for k, r in calc.ricette.items() if r["file"] == percorso_file]
    # prima la porzione, poi l'eventuale batch
    ids.sort(key=lambda k: calc.ricette[k]["pasto"] == "batch")
    out = ["## Valori nutrizionali per porzione", ""]
    out.append("| Versione | kcal | Carboidrati | Proteine | Grassi | Fibra |")
    out.append("|---|---:|---:|---:|---:|---:|")
    for k in ids:
        r = calc.ricette[k]
        for v, var in r["varianti"].items():
            m = calc.macro_variante(k, v)
            etichetta = var["etichetta"]
            if r["pasto"] == "batch":
                etichetta = "%s (%d g)" % (etichetta, round(calc.resa_batch(k)))
            a = m.arrotondato()
            out.append("| %s | %d | %dg | %dg | %dg | %dg |" % (
                etichetta, a["kcal"], a["c"], a["p"], a["g"], round(m.fibra)))
            if r.get("pezzi"):
                m1 = m * (1.0 / r["pezzi"])
                a1 = m1.arrotondato()
                out.append("| 1 pallina (%d g) | %d | %sg | %sg | %sg | %sg |" % (
                    round(calc.resa_batch(k) / r["pezzi"]), a1["kcal"],
                    fmt_g(m1.c), fmt_g(m1.p), fmt_g(m1.g), fmt_g(m1.fibra)))
    out.append("")
    out.append("Le kcal sono calcolate come 4×carboidrati + 4×proteine + 9×grassi + 2×fibra. "
               "Spezie, erbe, aglio, sale e succo di limone/lime sono trascurabili e non contati.")
    for k in ids:
        r = calc.ricette[k]
        for v, var in r["varianti"].items():
            out.append("")
            out.append("<details><summary>Dettaglio per ingrediente: %s, %s</summary>" % (
                r["titolo"], var["etichetta"]))
            out.append("")
            out.append(tabella_ingredienti(calc, k, v))
            out.append("")
            out.append("</details>")
    return "\n".join(out)


# --- piano ----------------------------------------------------------------------

def link_ricetta(calc, id_ricetta, da_cartella=""):
    r = calc.ricette[id_ricetta]
    return "[%s](%s%s)" % (r["titolo"], da_cartella, r["file"])


def pasti_calcolati(giorno):
    """I pasti del giorno con una ricetta (escluso l'eventuale pasto libero)."""
    return [p for p in giorno["pasti"] if not p.get("libero")]


def ha_pasto_libero(giorno):
    return any(p.get("libero") for p in giorno["pasti"])


def totale_giorno(calc, giorno):
    tot = Macro()
    for p in pasti_calcolati(giorno):
        tot = tot + calc.macro_variante(p["ricetta"], p["variante"])
    return tot


def budget_pasto_libero(calc, dati, giorno):
    """kcal disponibili per il pasto libero: obiettivo del giorno meno gli altri pasti."""
    return dati["obiettivi"][giorno["tipo"]]["kcal"] - int(round(totale_giorno(calc, giorno).kcal))


def tutti_i_giorni(dati):
    for sett in dati["settimane"]:
        for g in sett["giorni"]:
            yield sett, g


def tabella_giorno(calc, dati, giorno):
    ob = dati["obiettivi"][giorno["tipo"]]
    out = ["| Pasto | Ricetta | Versione | kcal | C | P | G | Note |",
           "|---|---|---|---:|---:|---:|---:|---|"]
    for p in giorno["pasti"]:
        if p.get("libero"):
            out.append("| **%s** | 🎉 **Pasto libero** | | *~%d* | | | | %s |" % (
                p["pasto"], budget_pasto_libero(calc, dati, giorno), p["nota"]))
            continue
        r = calc.ricette[p["ricetta"]]
        a = calc.macro_variante(p["ricetta"], p["variante"]).arrotondato()
        out.append("| **%s** | %s | %s | %d | %d | %d | %d | %s |" % (
            p["pasto"], link_ricetta(calc, p["ricetta"]), r["varianti"][p["variante"]]["etichetta"],
            a["kcal"], a["c"], a["p"], a["g"], p["nota"]))
    t = totale_giorno(calc, giorno).arrotondato()
    if ha_pasto_libero(giorno):
        out.append("| **Totale senza pasto libero** | | | **%d** | **%d** | **%d** | **%d** | |" % (
            t["kcal"], t["c"], t["p"], t["g"]))
        out.append("| *Obiettivo della giornata* | | | *%d* | | *%d* | | |" % (ob["kcal"], ob["p"]))
    else:
        out.append("| **Totale** | | | **%d** | **%d** | **%d** | **%d** | |" % (t["kcal"], t["c"], t["p"], t["g"]))
        out.append("| *Obiettivo* | | | *%d* | *%d* | *%d* | *%d* | |" % (ob["kcal"], ob["c"], ob["p"], ob["g"]))
    return "\n".join(out)


def tabella_obiettivi(dati):
    giorni_per_tipo = OrderedDict()
    for g in dati["settimane"][0]["giorni"]:
        nome = g["giorno"][:3] + ("*" if ha_pasto_libero(g) else "")
        giorni_per_tipo.setdefault(g["tipo"], []).append(nome)
    out = ["| Tipo giorno | Giorni | Calorie | Carboidrati | Proteine | Grassi |",
           "|---|---|---:|---:|---:|---:|"]
    for tipo, ob in dati["obiettivi"].items():
        out.append("| %s **%s** | %s | %d kcal | %dg | %dg | %dg |" % (
            ICONE_TIPO[tipo], ob["etichetta"], ", ".join(giorni_per_tipo.get(tipo, [])),
            ob["kcal"], ob["c"], ob["p"], ob["g"]))
    tol = dati["tolleranza"]
    bud = dati["budget_pasto_libero"]
    out.append("")
    out.append("\\* La domenica è un giorno di riposo con **un pasto libero**: il suo budget (%d-%d kcal) "
               "è l'obiettivo del giorno meno gli altri pasti." % (bud["min"], bud["max"]))
    out.append("")
    out.append("Obiettivi pensati per un **deficit calorico moderato** (dimagrimento graduale, circa 0,5-0,7 kg "
               "a settimana) con allenamento 3 volte a settimana. Ogni giornata rispetta l'obiettivo entro "
               "±%d kcal, ±%dg di carboidrati, ±%dg di proteine e ±%dg di grassi (verificato dai test in `tests/`)." % (
                   tol["kcal"], tol["c"], tol["p"], tol["g"]))
    return "\n".join(out)


def blocco_piano(calc, dati):
    out = ["## 📊 Obiettivi Nutrizionali", "", tabella_obiettivi(dati), "", "---", ""]
    out.append("## 📅 Due Settimane Tipo")
    out.append("")
    out.append("Alterna la **Settimana A** e la **Settimana B**: stessi obiettivi, ricette diverse. "
               "Ogni settimana ha la sua [lista spesa](lista_spesa.md).")
    for sett in dati["settimane"]:
        out += ["", "---", "", "## 🗓️ %s" % sett["nome"]]
        for g in sett["giorni"]:
            ob = dati["obiettivi"][g["tipo"]]
            titolo = "Riposo con pasto libero" if ha_pasto_libero(g) else ob["etichetta"]
            icona = "🎉" if ha_pasto_libero(g) else ICONE_TIPO[g["tipo"]]
            out += ["", "### %s %s %s - %s" % (icona, g["giorno"].upper(), sett["id"], titolo), "",
                    tabella_giorno(calc, dati, g)]
    out += ["", "---"]
    return "\n".join(out)


def blocco_sostituzioni(calc, dati):
    """Tabella delle ricette per pasto, con i macro: per scegliere sostituti simili."""
    usi = OrderedDict()
    for sett, g in tutti_i_giorni(dati):
        for p in pasti_calcolati(g):
            usi.setdefault((p["ricetta"], p["variante"]), []).append("%s-%s" % (sett["id"], g["giorno"][:3]))
    out = []
    for pasto, titolo in (("colazione", "Colazioni"), ("pranzo", "Pranzi"), ("cena", "Cene"), ("spuntino", "Spuntini")):
        out += ["#### %s" % titolo, "",
                "| Ricetta | Versione | kcal | C | P | G | Nel piano |",
                "|---|---|---:|---:|---:|---:|---|"]
        righe = []
        for k, r in calc.ricette.items():
            if r["pasto"] != pasto:
                continue
            for v, var in r["varianti"].items():
                a = calc.macro_variante(k, v).arrotondato()
                giorni = ", ".join(usi.get((k, v), [])) or "alternativa"
                righe.append((a["kcal"], "| %s | %s | %d | %d | %d | %d | %s |" % (
                    link_ricetta(calc, k), var["etichetta"], a["kcal"], a["c"], a["p"], a["g"], giorni)))
        out += [r for _, r in sorted(righe)]
        out.append("")
    out.append("Regola pratica: scambia due ricette dello stesso pasto se le kcal differiscono di meno di 100 "
               "e i grammi di proteine di meno di 10.")
    return "\n".join(out)


def blocco_readme_obiettivi(calc, dati):
    return tabella_obiettivi(dati)


def blocco_readme_esempio(calc, dati):
    g = dati["settimane"][0]["giorni"][1]
    out = ["### %s A (Giorno di %s - %d kcal)" % (g["giorno"], dati["obiettivi"][g["tipo"]]["etichetta"],
                                                   dati["obiettivi"][g["tipo"]]["kcal"]), "",
           "| Pasto | Ricetta | Macro |", "|---|---|---|"]
    for p in pasti_calcolati(g):
        out.append("| **%s** | %s | %s |" % (p["pasto"], link_ricetta(calc, p["ricetta"]),
                                            riga_macro(calc.macro_variante(p["ricetta"], p["variante"]))))
    out.append("| **Totale** | | **%s** |" % riga_macro(totale_giorno(calc, g)))
    return "\n".join(out)


# --- spesa ----------------------------------------------------------------------

def quantita_spesa(calc, id_alim, grammi):
    al = calc.alimenti[id_alim]
    if "unita" in al:
        n = grammi / al["unita"]["g"]
        return "%d %s" % (int(math.ceil(n - 0.05)), "uova" if al["unita"]["nome"] == "uovo" else "albumi")
    if grammi >= 1000:
        return ("%.2f kg" % (grammi / 1000.0)).replace(".", ",")
    return "%d g" % int(math.ceil(grammi - 1e-9))


def fabbisogno_settimana(calc, settimana):
    pasti = [(p["ricetta"], p["variante"]) for g in settimana["giorni"] for p in pasti_calcolati(g)]
    return calc.fabbisogno(pasti)


def blocco_spesa(calc, settimana):
    fab = fabbisogno_settimana(calc, settimana)
    # gli albumi si comprano come uova
    if "albume" in fab:
        n_albumi = int(math.ceil(fab["albume"]["totale"] / calc.alimenti["albume"]["unita"]["g"] - 0.05))
    else:
        n_albumi = 0
    out = []
    per_cat = OrderedDict((c, []) for c in ORDINE_CATEGORIE)
    for id_alim, voce in fab.items():
        cat = calc.alimenti[id_alim]["categoria"]
        if cat == "nessuna":
            continue
        per_cat[cat].append((calc.alimenti[id_alim]["nome"], id_alim, voce))
    for cat, titolo in ORDINE_CATEGORIE.items():
        voci = sorted(per_cat[cat])
        if not voci:
            continue
        out += ["### %s" % titolo, ""]
        for nome, id_alim, voce in voci:
            if id_alim == "albume":
                out.append("- [ ] **Albumi**: %d (da %d uova in più, oppure albume in brick)" % (n_albumi, n_albumi))
            else:
                out.append("- [ ] **%s**: %s" % (nome, quantita_spesa(calc, id_alim, voce["totale"])))
            dettagli = ["%s %s" % (et, fmt_g(g) + " g") for et, g in voce["dettaglio"].items()]
            out.append("  - " + " · ".join(dettagli))
        out.append("")
    return "\n".join(out)


def blocco_readme_spesa(calc, dati):
    fab = fabbisogno_settimana(calc, dati["settimane"][0])
    principali = ["petto_pollo", "salmone", "merluzzo", "tonno_naturale", "tacchino_macinato",
                  "manzo_macinato_90", "uovo", "yogurt_greco_0", "latte_ps", "proteine_polvere",
                  "riso_basmati", "pane_integrale", "banana"]
    righe = []
    for k in principali:
        if k in fab:
            righe.append("- **%s**: %s" % (calc.alimenti[k]["nome"], quantita_spesa(calc, k, fab[k]["totale"])))
    return "\n".join(righe)


# --- registro dei blocchi -------------------------------------------------------

def blocchi():
    """{percorso: [(nome_blocco, funzione(calc, dati) -> testo)]}"""
    calc = Calcolatore()
    reg = OrderedDict()
    for k, r in calc.ricette.items():
        reg.setdefault(r["file"], [("macro", lambda c, d, f=r["file"]: blocco_macro_file(c, f))])
    reg["piano_settimanale.md"] = [("piano", blocco_piano), ("sostituzioni", blocco_sostituzioni)]
    reg["README.md"] = [("obiettivi", blocco_readme_obiettivi), ("esempio", blocco_readme_esempio),
                        ("spesa", blocco_readme_spesa)]
    reg["lista_spesa.md"] = [("spesa_%s" % sett["id"], lambda c, d, i=i: blocco_spesa(c, d["settimane"][i]))
                             for i, sett in enumerate(piano()["settimane"])]
    return calc, reg


def genera_tutto():
    """Restituisce {percorso: (testo_attuale, testo_rigenerato)}."""
    calc, reg = blocchi()
    dati = piano()
    risultato = OrderedDict()
    for rel, lista in reg.items():
        percorso = os.path.join(RADICE, rel)
        with open(percorso, encoding="utf-8") as f:
            attuale = f.read()
        nuovo = attuale
        for nome, fn in lista:
            nuovo = sostituisci_blocco(nuovo, nome, fn(calc, dati), rel)
        risultato[rel] = (attuale, nuovo)
    return risultato


def main(argv):
    check = "--check" in argv
    da_aggiornare = []
    for rel, (attuale, nuovo) in genera_tutto().items():
        if attuale != nuovo:
            da_aggiornare.append(rel)
            if not check:
                with open(os.path.join(RADICE, rel), "w", encoding="utf-8") as f:
                    f.write(nuovo)
    if check:
        if da_aggiornare:
            print("Da rigenerare: " + ", ".join(da_aggiornare))
            return 1
        print("Tutto aggiornato.")
        return 0
    print("Aggiornati: " + (", ".join(da_aggiornare) or "nessuno"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
