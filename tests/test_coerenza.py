"""Test di coerenza interna del piano alimentare.

Esegui dalla cartella del progetto:
    python3 -m unittest discover -s tests -v
"""

import glob
import os
import re
import sys
import unittest

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(QUI), "strumenti"))

import genera  # noqa: E402
from nutrizione import RADICE, Calcolatore, piano  # noqa: E402

BLOCCO_GENERATO = re.compile(r"<!-- GENERATO:(\w+):inizio -->.*?<!-- GENERATO:\1:fine -->", re.S)


def leggi(rel):
    with open(os.path.join(RADICE, rel), encoding="utf-8") as f:
        return f.read()


def senza_blocchi_generati(testo):
    return BLOCCO_GENERATO.sub("", testo)


def file_markdown():
    return sorted(os.path.relpath(p, RADICE) for p in
                  glob.glob(os.path.join(RADICE, "*.md")) + glob.glob(os.path.join(RADICE, "ricette", "*", "*.md")))


class TestAlimenti(unittest.TestCase):
    def setUp(self):
        self.calc = Calcolatore()

    def test_campi_e_valori_plausibili(self):
        for k, a in self.calc.alimenti.items():
            with self.subTest(alimento=k):
                for campo in ("nome", "categoria", "c", "p", "g", "fibra"):
                    self.assertIn(campo, a)
                for campo in ("c", "p", "g", "fibra"):
                    self.assertGreaterEqual(a[campo], 0)
                # in 100 g non possono esserci piu' di 100 g di macronutrienti
                self.assertLessEqual(a["c"] + a["p"] + a["g"] + a["fibra"], 100.5)
                self.assertIn(a["categoria"], list(genera.ORDINE_CATEGORIE) + ["nessuna"])

    def test_kcal_tipiche(self):
        """Qualche controllo a campione contro valori noti (kcal per 100 g, ±8%)."""
        attesi = {"olio_evo": 900, "petto_pollo": 103, "riso_basmati": 350, "avena_fiocchi": 375,
                  "uovo": 138, "salmone": 200, "mandorle": 600, "banana": 90, "pasta_integrale": 345,
                  "parmigiano": 390, "yogurt_greco_0": 55, "proteine_polvere": 390}
        for k, kcal in attesi.items():
            with self.subTest(alimento=k):
                reale = self.calc.macro_ingrediente({"id": k, "g": 100}).kcal
                self.assertAlmostEqual(reale, kcal, delta=kcal * 0.08)


class TestRicette(unittest.TestCase):
    def setUp(self):
        self.calc = Calcolatore()

    def test_riferimenti_validi(self):
        for k, r in self.calc.ricette.items():
            with self.subTest(ricetta=k):
                self.assertTrue(os.path.exists(os.path.join(RADICE, r["file"])), r["file"])
                self.assertIn(r["pasto"], ("colazione", "pranzo", "cena", "spuntino", "batch"))
                self.assertTrue(r["varianti"])
                for var in r["varianti"].values():
                    for ing in var["ingredienti"]:
                        if "ricetta" in ing:
                            self.assertEqual(self.calc.ricette[ing["ricetta"]]["pasto"], "batch")
                        else:
                            self.assertIn(ing["id"], self.calc.alimenti)
                        self.assertGreater(self.calc.grammi(ing), 0)

    def test_dosi_nei_dati_compaiono_nel_testo(self):
        """Ogni riga ingrediente dei dati deve esistere, identica, nella ricetta .md."""
        for k, r in self.calc.ricette.items():
            testo = senza_blocchi_generati(leggi(r["file"]))
            for v, var in r["varianti"].items():
                for ing in var["ingredienti"]:
                    with self.subTest(ricetta=k, variante=v, riga=ing["testo"]):
                        self.assertIn(ing["testo"], testo)

    def test_numero_nel_testo_uguale_ai_grammi(self):
        """Se la riga dichiara grammi, ml, uova o palline, devono coincidere con i dati."""
        for k, r in self.calc.ricette.items():
            for v, var in r["varianti"].items():
                for ing in var["ingredienti"]:
                    t = ing["testo"]
                    with self.subTest(ricetta=k, riga=t):
                        g = re.findall(r"(?<![\d,.])(\d+)g\b", t)
                        ml = re.findall(r"(?<![\d,.])(\d+)ml\b", t)
                        uova = re.match(r"(\d+) (uova|uovo)", t)
                        albumi = re.match(r"(\d+) album[ei]", t)
                        palline = re.match(r"(\d+) palline", t)
                        if "pezzi" in ing:
                            self.assertTrue(palline)
                            self.assertEqual(int(palline.group(1)), ing["pezzi"])
                        elif g:
                            self.assertEqual(int(g[-1]), ing["g"])
                        elif ml:
                            # liquidi: 1 ml ~ 1 g; olio e miele hanno anche i grammi
                            self.assertAlmostEqual(int(ml[0]), ing["g"], delta=ing["g"] * 0.15)
                        elif uova:
                            per_uovo = 45 if "piccolo" in t else 50
                            self.assertEqual(int(uova.group(1)) * per_uovo, ing["g"])
                        elif albumi:
                            self.assertEqual(int(albumi.group(1)) * 33, ing["g"])
                        else:
                            self.assertIn(ing.get("id"), ("cipollotto",), "riga senza quantita' verificabile")

    def test_ogni_file_ricetta_ha_la_tabella_generata(self):
        for rel in sorted(set(r["file"] for r in self.calc.ricette.values())):
            with self.subTest(file=rel):
                self.assertIn("<!-- GENERATO:macro:inizio -->", leggi(rel))

    def test_ogni_file_ricetta_e_nei_dati(self):
        nei_dati = set(r["file"] for r in self.calc.ricette.values())
        for p in glob.glob(os.path.join(RADICE, "ricette", "*", "*.md")):
            with self.subTest(file=p):
                self.assertIn(os.path.relpath(p, RADICE), nei_dati)

    def test_resa_batch_dichiarata(self):
        """La resa scritta nella ricetta batch deve corrispondere alla somma degli ingredienti (±5%)."""
        for k, r in self.calc.ricette.items():
            if r["pasto"] != "batch":
                continue
            with self.subTest(ricetta=k):
                testo = senza_blocchi_generati(leggi(r["file"]))
                m = re.search(r"\*\*Resa\*\*: circa (\d+)g", testo)
                self.assertTrue(m, "manca la riga '**Resa**: circa NNNg'")
                self.assertAlmostEqual(int(m.group(1)), self.calc.resa_batch(k), delta=self.calc.resa_batch(k) * 0.05)


class TestPiano(unittest.TestCase):
    def setUp(self):
        self.calc = Calcolatore()
        self.dati = piano()

    def test_obiettivi_coerenti_con_le_kcal(self):
        """4C + 4P + 9G deve stare poco sotto le kcal obiettivo (il resto e' la fibra, ~25-40 g)."""
        for tipo, o in self.dati["obiettivi"].items():
            with self.subTest(tipo=tipo):
                da_macro = 4 * o["c"] + 4 * o["p"] + 9 * o["g"]
                self.assertTrue(0 <= o["kcal"] - da_macro <= 100, (tipo, da_macro, o["kcal"]))

    def test_proteine_non_calano_nei_giorni_di_allenamento(self):
        o = self.dati["obiettivi"]
        self.assertGreaterEqual(o["allenamento"]["p"], o["riposo"]["p"])
        self.assertGreater(o["allenamento"]["c"], o["riposo"]["c"])
        self.assertGreater(o["allenamento"]["kcal"], o["riposo"]["kcal"])

    def test_struttura_settimane(self):
        self.assertGreaterEqual(len(self.dati["settimane"]), 2)
        for sett in self.dati["settimane"]:
            giorni = [g["giorno"] for g in sett["giorni"]]
            self.assertEqual(giorni, ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"])
            for g in sett["giorni"]:
                with self.subTest(settimana=sett["id"], giorno=g["giorno"]):
                    self.assertIn(g["tipo"], self.dati["obiettivi"])
                    self.assertEqual([p["pasto"] for p in g["pasti"]],
                                     ["Colazione", "Spuntino Mattina", "Pranzo", "Spuntino Pomeriggio", "Cena"])
                    liberi = [p for p in g["pasti"] if p.get("libero")]
                    # un solo pasto libero, solo la domenica, solo in un giorno di riposo
                    self.assertEqual(len(liberi), 1 if g["giorno"] == "Domenica" else 0)
                    if liberi:
                        self.assertEqual(g["tipo"], "riposo")

    def test_tre_allenamenti_a_settimana(self):
        for sett in self.dati["settimane"]:
            with self.subTest(settimana=sett["id"]):
                self.assertEqual(sum(g["tipo"] == "allenamento" for g in sett["giorni"]), 3)

    def test_ricette_del_piano_esistono_e_sono_del_pasto_giusto(self):
        attesi = {"Colazione": "colazione", "Pranzo": "pranzo", "Cena": "cena",
                  "Spuntino Mattina": "spuntino", "Spuntino Pomeriggio": "spuntino"}
        for sett, g in genera.tutti_i_giorni(self.dati):
            for p in genera.pasti_calcolati(g):
                with self.subTest(settimana=sett["id"], giorno=g["giorno"], pasto=p["pasto"]):
                    r = self.calc.ricette[p["ricetta"]]
                    self.assertIn(p["variante"], r["varianti"])
                    self.assertEqual(r["pasto"], attesi[p["pasto"]])
                    self.assertFalse(r.get("alternativa"), "una ricetta 'alternativa' non deve stare nel piano")

    def test_varianti_per_tipo_di_giorno(self):
        """Una variante 'riposo' o 'allenamento' si usa solo nei giorni di quel tipo."""
        for sett, g in genera.tutti_i_giorni(self.dati):
            for p in genera.pasti_calcolati(g):
                if p["variante"] in self.dati["obiettivi"]:
                    with self.subTest(settimana=sett["id"], giorno=g["giorno"], pasto=p["pasto"]):
                        self.assertEqual(p["variante"], g["tipo"])

    def test_ogni_ricetta_non_alternativa_e_usata(self):
        usate = set((p["ricetta"], p["variante"]) for _, g in genera.tutti_i_giorni(self.dati)
                    for p in genera.pasti_calcolati(g))
        for k, r in self.calc.ricette.items():
            if r["pasto"] == "batch" or r.get("alternativa"):
                continue
            for v in r["varianti"]:
                with self.subTest(ricetta=k, variante=v):
                    self.assertIn((k, v), usate)

    def test_nessuna_ricetta_principale_ripetuta_nella_stessa_settimana(self):
        """Pranzi e cene non si ripetono nella stessa settimana (varietà)."""
        for sett in self.dati["settimane"]:
            principali = [p["ricetta"] for g in sett["giorni"] for p in genera.pasti_calcolati(g)
                          if p["pasto"] in ("Pranzo", "Cena")]
            with self.subTest(settimana=sett["id"]):
                self.assertEqual(len(principali), len(set(principali)), principali)

    def test_totali_giornalieri_entro_tolleranza(self):
        tol = self.dati["tolleranza"]
        for sett, g in genera.tutti_i_giorni(self.dati):
            if genera.ha_pasto_libero(g):
                continue
            tot = genera.totale_giorno(self.calc, g).arrotondato()
            ob = self.dati["obiettivi"][g["tipo"]]
            for campo in ("kcal", "c", "p", "g"):
                with self.subTest(settimana=sett["id"], giorno=g["giorno"], campo=campo):
                    self.assertLessEqual(abs(tot[campo] - ob[campo]), tol[campo],
                                         "%s %s: %d contro obiettivo %d" % (g["giorno"], campo, tot[campo], ob[campo]))

    def test_budget_pasto_libero(self):
        bud = self.dati["budget_pasto_libero"]
        for sett, g in genera.tutti_i_giorni(self.dati):
            if genera.ha_pasto_libero(g):
                with self.subTest(settimana=sett["id"], giorno=g["giorno"]):
                    b = genera.budget_pasto_libero(self.calc, self.dati, g)
                    self.assertTrue(bud["min"] <= b <= bud["max"], b)

    def test_proteine_anche_nella_domenica(self):
        """Anche senza il pasto libero, la domenica deve arrivare ad almeno il 65% delle proteine."""
        for sett, g in genera.tutti_i_giorni(self.dati):
            if genera.ha_pasto_libero(g):
                with self.subTest(settimana=sett["id"]):
                    p = genera.totale_giorno(self.calc, g).p
                    self.assertGreaterEqual(p, 0.65 * self.dati["obiettivi"][g["tipo"]]["p"])

    def test_poche_proteine_in_polvere(self):
        """Proteine soprattutto da cibo vero: in polvere al massimo 15% delle proteine settimanali."""
        for sett in self.dati["settimane"]:
            pasti = [(p["ricetta"], p["variante"]) for g in sett["giorni"] for p in genera.pasti_calcolati(g)]
            tot_p = sum(self.calc.macro_variante(r, v).p for r, v in pasti)
            fab = self.calc.fabbisogno(pasti)
            # il batch di energy balls si conta solo per la parte mangiata
            polvere = 0.0
            for r, v in pasti:
                for ing in self.calc.ricette[r]["varianti"][v]["ingredienti"]:
                    if ing.get("id") == "proteine_polvere":
                        polvere += ing["g"] * 0.78
                    if "ricetta" in ing:
                        b = self.calc.ricette[ing["ricetta"]]
                        quota = self.calc.grammi(ing) / self.calc.resa_batch(ing["ricetta"])
                        for i2 in list(b["varianti"].values())[0]["ingredienti"]:
                            if i2.get("id") == "proteine_polvere":
                                polvere += i2["g"] * quota * 0.78
            with self.subTest(settimana=sett["id"]):
                self.assertLessEqual(polvere / tot_p, 0.15, "%.0f%%" % (100 * polvere / tot_p))

    def test_alternative_paragonabili(self):
        """Le ricette alternative devono poter sostituire un pasto del piano (kcal entro ±15%)."""
        for k, r in self.calc.ricette.items():
            if not r.get("alternativa"):
                continue
            stessi = [self.calc.macro_variante(kk, v).kcal for kk, rr in self.calc.ricette.items()
                      if rr["pasto"] == r["pasto"] and not rr.get("alternativa") for v in rr["varianti"]]
            for v in r["varianti"]:
                with self.subTest(ricetta=k):
                    kcal = self.calc.macro_variante(k, v).kcal
                    self.assertTrue(min(stessi) * 0.85 <= kcal <= max(stessi) * 1.15)


class TestDocumenti(unittest.TestCase):
    def test_parti_generate_aggiornate(self):
        for rel, (attuale, nuovo) in genera.genera_tutto().items():
            with self.subTest(file=rel):
                self.assertEqual(attuale, nuovo, "esegui: python3 strumenti/genera.py")

    def test_nessun_macro_scritto_a_mano(self):
        """Fuori dalle parti generate non devono esserci valori nutrizionali scritti a mano:
        sono quelli che in passato si sono disallineati dalle ricette."""
        schemi = [re.compile(r"\d+\s*kcal\s*·\s*\d+\s*C"),           # 800 kcal · 100C · ...
                  re.compile(r"^\s*-\s*(Calorie|Carboidrati|Proteine|Grassi):\s*\d", re.M),
                  re.compile(r"Totale (Giorno|settimana)\W*:?\**\s*~?\d")]
        for rel in file_markdown():
            testo = senza_blocchi_generati(leggi(rel))
            for s in schemi:
                with self.subTest(file=rel, schema=s.pattern):
                    trovati = s.findall(testo)
                    self.assertFalse(trovati, "%s: %r" % (rel, s.search(testo).group(0) if trovati else ""))

    def test_link_interni_validi(self):
        link = re.compile(r"\]\(([^)#\s]+)(#[^)]*)?\)")
        for rel in file_markdown():
            base = os.path.dirname(os.path.join(RADICE, rel))
            for destinazione, _ in link.findall(leggi(rel)):
                if re.match(r"[a-z]+:", destinazione) or destinazione.startswith("../../"):
                    continue  # link esterni e link alle pagine GitHub (issues)
                with self.subTest(file=rel, link=destinazione):
                    self.assertTrue(os.path.exists(os.path.normpath(os.path.join(base, destinazione))))

    def test_ancore_interne_valide(self):
        """I link del tipo file.md#sezione devono puntare a un titolo esistente."""
        link = re.compile(r"\]\(([^)#\s]*)#([^)\s]+)\)")

        def ancora(titolo):
            t = titolo.strip().lower()
            t = re.sub(r"[^\w\- ]", "", t, flags=re.U)
            return t.replace(" ", "-")

        for rel in file_markdown():
            base = os.path.dirname(os.path.join(RADICE, rel))
            for destinazione, frammento in link.findall(leggi(rel)):
                if re.match(r"[a-z]+:", destinazione):
                    continue
                bersaglio = os.path.normpath(os.path.join(base, destinazione)) if destinazione else os.path.join(RADICE, rel)
                with open(bersaglio, encoding="utf-8") as f:
                    titoli = [ancora(m) for m in re.findall(r"^#+\s+(.*)$", f.read(), re.M)]
                with self.subTest(file=rel, ancora=frammento):
                    self.assertIn(frammento, titoli)

    def test_conteggio_ricette_dichiarato(self):
        n = len(glob.glob(os.path.join(RADICE, "ricette", "*", "*.md")))
        for rel in ("README.md", "piano_settimanale.md"):
            testo = leggi(rel)
            for dichiarato in re.findall(r"(\d+) ricette (?:dettagliate|complete)|Ricette-(\d+)", testo):
                with self.subTest(file=rel, dichiarato=dichiarato):
                    self.assertEqual(int(dichiarato[0] or dichiarato[1]), n)
        # "### Colazioni (5 ricette)" ecc. nel README
        cartelle = {"Colazioni": "colazioni", "Pranzi": "pranzi", "Cene": "cene", "Spuntini": "spuntini"}
        for titolo, k in re.findall(r"^### (\w+) \((\d+) ricette\)", leggi("README.md"), re.M):
            with self.subTest(categoria=titolo):
                reali = len(glob.glob(os.path.join(RADICE, "ricette", cartelle[titolo], "*.md")))
                self.assertEqual(int(k), reali)

    def test_tabella_sostituzioni_copre_tutte_le_ricette(self):
        """Ogni ricetta (non batch) compare nella tabella delle sostituzioni del piano."""
        calc = Calcolatore()
        testo = leggi("piano_settimanale.md")
        for k, r in calc.ricette.items():
            if r["pasto"] != "batch":
                with self.subTest(ricetta=k):
                    self.assertIn("(%s)" % r["file"], testo)


if __name__ == "__main__":
    unittest.main()
