"""Calcolo dei valori nutrizionali a partire dai dati in dati/.

Unica fonte di verita':
  dati/alimenti.json  valori per 100 g di ogni alimento
  dati/ricette.json   dosi in grammi di ogni ricetta (e varianti)
  dati/piano.json     obiettivi giornalieri e pasti della settimana

Tutti i numeri che compaiono nei file .md tra i marcatori GENERATO
sono prodotti da strumenti/genera.py a partire da qui.
"""

import json
import math
import os
from collections import OrderedDict

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATI = os.path.join(RADICE, "dati")

KCAL_PER_G = {"c": 4, "p": 4, "g": 9, "fibra": 2}
CAMPI = ("c", "p", "g", "fibra")


def carica(nome):
    with open(os.path.join(DATI, nome), encoding="utf-8") as f:
        return json.load(f, object_pairs_hook=OrderedDict)


def alimenti():
    return OrderedDict((k, v) for k, v in carica("alimenti.json").items() if not k.startswith("_"))


def ricette():
    return OrderedDict((k, v) for k, v in carica("ricette.json").items() if not k.startswith("_"))


def piano():
    return carica("piano.json")


class Macro(object):
    """Grammi di carboidrati, proteine, grassi, fibra; kcal derivate."""

    __slots__ = CAMPI

    def __init__(self, c=0.0, p=0.0, g=0.0, fibra=0.0):
        self.c, self.p, self.g, self.fibra = c, p, g, fibra

    @property
    def kcal(self):
        return sum(getattr(self, k) * KCAL_PER_G[k] for k in CAMPI)

    def __add__(self, altro):
        return Macro(*(getattr(self, k) + getattr(altro, k) for k in CAMPI))

    def __mul__(self, fattore):
        return Macro(*(getattr(self, k) * fattore for k in CAMPI))

    __rmul__ = __mul__

    def arrotondato(self):
        """Valori interi come compaiono nei documenti."""
        return {"kcal": int(round(self.kcal)), "c": int(round(self.c)),
                "p": int(round(self.p)), "g": int(round(self.g))}

    def __repr__(self):
        a = self.arrotondato()
        return "%(kcal)d kcal %(c)dC %(p)dP %(g)dG" % a


def per_100g(alimento):
    return Macro(alimento["c"], alimento["p"], alimento["g"], alimento["fibra"])


class Calcolatore(object):
    def __init__(self):
        self.alimenti = alimenti()
        self.ricette = ricette()

    # --- ricette batch (hummus, energy balls) ---------------------------------
    def resa_batch(self, id_ricetta):
        """Peso totale in grammi di una ricetta batch (somma degli ingredienti)."""
        var = self._unica_variante(id_ricetta)
        return sum(self.grammi(i) for i in var["ingredienti"])

    def _unica_variante(self, id_ricetta):
        varianti = self.ricette[id_ricetta]["varianti"]
        if len(varianti) != 1:
            raise ValueError("la ricetta batch %s deve avere una sola variante" % id_ricetta)
        return list(varianti.values())[0]

    def grammi(self, ing):
        """Grammi effettivi di una riga ingrediente."""
        if "g" in ing:
            return ing["g"]
        if "pezzi" in ing:
            r = self.ricette[ing["ricetta"]]
            return self.resa_batch(ing["ricetta"]) * ing["pezzi"] / float(r["pezzi"])
        raise ValueError("ingrediente senza quantita': %r" % (ing,))

    # --- macro ------------------------------------------------------------------
    def macro_ingrediente(self, ing):
        g = self.grammi(ing)
        if "ricetta" in ing:
            totale = self.macro_variante(ing["ricetta"], None)
            return totale * (g / self.resa_batch(ing["ricetta"]))
        return per_100g(self.alimenti[ing["id"]]) * (g / 100.0)

    def macro_variante(self, id_ricetta, variante):
        r = self.ricette[id_ricetta]
        if variante is None:
            var = self._unica_variante(id_ricetta)
        else:
            var = r["varianti"][variante]
        tot = Macro()
        for ing in var["ingredienti"]:
            tot = tot + self.macro_ingrediente(ing)
        return tot

    def macro_porzione(self, id_ricetta, variante):
        """Macro di una porzione: per le ricette batch, il totale diviso le porzioni."""
        r = self.ricette[id_ricetta]
        tot = self.macro_variante(id_ricetta, variante)
        return tot * (1.0 / r.get("porzioni_batch", 1))

    # --- spesa -------------------------------------------------------------------
    def fabbisogno(self, pasti):
        """Grammi di ogni alimento per una lista di (id_ricetta, variante).

        Le ricette batch (hummus, energy balls) si preparano intere: si conta
        il numero di batch necessari, arrotondato per eccesso.
        Restituisce {alimento: {"totale": g, "dettaglio": {etichetta: g}}}.
        """
        out = OrderedDict()
        uso_batch = OrderedDict()

        def aggiungi(id_alim, g, etichetta):
            voce = out.setdefault(id_alim, {"totale": 0.0, "dettaglio": OrderedDict()})
            voce["totale"] += g
            voce["dettaglio"][etichetta] = voce["dettaglio"].get(etichetta, 0.0) + g

        for id_ricetta, variante in pasti:
            r = self.ricette[id_ricetta]
            for ing in r["varianti"][variante]["ingredienti"]:
                if "ricetta" in ing:
                    uso_batch[ing["ricetta"]] = uso_batch.get(ing["ricetta"], 0.0) + self.grammi(ing)
                else:
                    aggiungi(ing["id"], ing["g"], r["titolo_breve"])

        for id_batch, g_usati in uso_batch.items():
            n = int(math.ceil(g_usati / self.resa_batch(id_batch) - 1e-9))
            var = self._unica_variante(id_batch)
            etichetta = "%s (%d batch)" % (self.ricette[id_batch]["titolo_breve"], n)
            for ing in var["ingredienti"]:
                aggiungi(ing["id"], ing["g"] * n, etichetta)
        return out
