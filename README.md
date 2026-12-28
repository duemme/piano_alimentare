# 🍽️ Piano Alimentare Settimanale

> Piano nutrizionale completo per fitness con integrazione Bimby TM31 e focus su cucina italiana e internazionale

[![Bimby TM31](https://img.shields.io/badge/Bimby-TM31%20Optimized-00a86b?style=flat-square&logo=data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAA4AAAAOCAYAAAAfSC3RAAAABHNCSVQICAgIfAhkiAAAAAlwSFlzAAAAxAAAAMQBwzAkQAAAABl0RVh0U29mdHdhcmUAd3d3Lmlua3NjYXBlLm9yZ5vuPBoAAABnSURBVCiRY2AYBaNgFIwCmgFGRkb/DAwMTxgYGP4S4WYmBgYGZgYGhv8MDAwvGRgY/hPh5v8gNRgaUdxISMOHDx/+49NAyM3/cWnA5Wb0MBg1cNTAUQNHDRw1cBSMglEwRAEDAwMAacEPtlmXmWQAAAAASUVORK5CYII=)](https://www.bimby.it)
[![Ricette](https://img.shields.io/badge/Ricette-28%20complete-blue?style=flat-square)](ricette/)
[![Meal Prep](https://img.shields.io/badge/Meal%20Prep-Ready-orange?style=flat-square)](meal_prep_guide.md)
[![Licenza](https://img.shields.io/badge/Licenza-MIT-lightgrey?style=flat-square)](LICENSE)

---

## 📊 Obiettivi Nutrizionali

<!-- GENERATO:obiettivi:inizio -->
<!-- Sezione generata da strumenti/genera.py a partire da dati/: non modificarla a mano, cambia i dati e rilancia lo script. -->
| Tipo giorno | Giorni | Calorie | Carboidrati | Proteine | Grassi |
|---|---|---:|---:|---:|---:|
| 🔵 **Riposo** | Lun, Mer, Ven, Dom* | 2300 kcal | 235g | 160g | 75g |
| 🟢 **Allenamento** | Mar, Gio, Sab | 2600 kcal | 315g | 160g | 70g |

\* La domenica è un giorno di riposo con **un pasto libero**: il suo budget (750-1100 kcal) è l'obiettivo del giorno meno gli altri pasti.

Obiettivi pensati per un **deficit calorico moderato** (dimagrimento graduale, circa 0,5-0,7 kg a settimana) con allenamento 3 volte a settimana. Ogni giornata rispetta l'obiettivo entro ±60 kcal, ±15g di carboidrati, ±8g di proteine e ±6g di grassi (verificato dai test in `tests/`).
<!-- GENERATO:obiettivi:fine -->

---

## 🚀 Quick Start

### 1️⃣ Leggi il Piano Settimanale
👉 **[Piano Settimanale Completo](piano_settimanale.md)** - Tabella con tutti i pasti della settimana

### 2️⃣ Fai la Spesa
👉 **[Lista Spesa Organizzata](lista_spesa.md)** - Ingredienti per categoria con quantità precise

### 3️⃣ Meal Prep Domenica (Opzionale)
👉 **[Guida Meal Prep con Bimby](meal_prep_guide.md)** - Timeline 2-3h per preparare tutta la settimana

### 4️⃣ Consulta le Ricette
👉 **[Cartella Ricette](ricette/)** - 28 ricette dettagliate con macro e istruzioni Bimby/tradizionali

### 5️⃣ Personalizza (se serve)
👉 **[Guida Consultazione](guida_consultazione.md)** - Sostituzioni, FAQ, tips

---

## 📁 Struttura Progetto

```
piano_alimentare/
├── README.md                      ← Stai qui! 👈
├── piano_settimanale.md           ← Piano completo settimana
├── lista_spesa.md                 ← Shopping list organizzata
├── guida_consultazione.md         ← Come usare e personalizzare
├── meal_prep_guide.md             ← 🎁 BONUS: Guida meal prep Bimby
│
├── ricette/
│   ├── colazioni/                 ← 6 colazioni (🤖🍳🔄⚡)
│   ├── pranzi/                    ← 8 pranzi (italiani + internazionali)
│   ├── cene/                      ← 8 cene (veloci e bilanciate)
│   └── spuntini/                  ← 6 snack (meal prep ready)
│
├── dati/                          ← Fonte unica dei numeri
│   ├── alimenti.json              ← Valori per 100g (CREA/USDA)
│   ├── ricette.json               ← Dosi di ogni ricetta
│   └── piano.json                 ← Obiettivi e pasti della settimana
├── strumenti/
│   ├── nutrizione.py              ← Calcolo dei valori
│   └── genera.py                  ← Rigenera tabelle di ricette, piano, spesa
└── tests/
    └── test_coerenza.py           ← Test di coerenza interna
```

## 🧮 Come Sono Calcolati i Numeri

Tutti i valori nutrizionali (ricette, giornate, lista spesa) sono **calcolati dalle dosi**, non scritti a mano:

1. `dati/alimenti.json` contiene carboidrati, proteine, grassi e fibra per 100g di ogni alimento; le kcal si ricavano come 4×C + 4×P + 9×G + 2×fibra
2. `dati/ricette.json` contiene le dosi in grammi di ogni ricetta, con la riga esatta del file `.md` a cui corrispondono
3. `python3 strumenti/genera.py` riscrive le sezioni marcate `GENERATO` nei file `.md`
4. `python3 -m unittest discover -s tests -v` verifica che:
   - ogni dose scritta nelle ricette coincida con i dati
   - ogni giornata rispetti gli obiettivi (±60 kcal, ±15g C, ±8g P, ±6g G)
   - le sezioni generate siano aggiornate e non ci siano macro scritti a mano altrove
   - link e àncore interne funzionino, la lista spesa copra il piano, ecc.

**Per cambiare una ricetta**: modifica la dose nel `.md` e in `dati/ricette.json`, poi lancia `genera.py` e i test.

---

## 🍳 Ricette per Categoria

### Colazioni (6 ricette)
- 🤖 [Porridge Proteico con Cannella](ricette/colazioni/porridge_proteico.md) - Bimby 8 min
- 🔄 [Shakshuka Express](ricette/colazioni/shakshuka_express.md) - Bimby o padella
- 🤖 [Pancakes Proteici](ricette/colazioni/pancakes_proteici.md) - Impasto Bimby veloce
- 🍳 [Yogurt Greco Bowl](ricette/colazioni/yogurt_greco_bowl.md) - Con granola homemade
- 🍳 [Toast Uova e Avocado](ricette/colazioni/toast_uova_avocado.md) - Classico veloce
- ⚡ [Overnight Oats Yogurt e Frutti di Bosco](ricette/colazioni/overnight_oats.md) - 5 min la sera prima, zero cottura

### Pranzi (8 ricette)
- 🤖 [Risotto ai Funghi Porcini con Pollo](ricette/pranzi/risotto_funghi_porcini.md) - **TOP Bimby!**
- 🤖 [Poké Bowl con Salmone](ricette/pranzi/poke_bowl_salmone.md) - Riso+vapore simultaneo
- 🤖 [Pollo al Curry con Riso Basmati](ricette/pranzi/pollo_curry_riso.md) - Tutto automatico
- 🤖 [Burrito Bowl Proteica](ricette/pranzi/burrito_bowl.md) - Riso+fagioli insieme
- 🍳 [Pasta Integrale Pollo Pomodoro](ricette/pranzi/pasta_pollo_pomodoro.md) - Classico italiano
- 🤖 [Buddha Bowl Ceci Speziati](ricette/pranzi/buddha_bowl_ceci.md) - Quinoa Bimby perfetta
- 🤖 [Insalata di Farro con Tonno](ricette/pranzi/insalata_farro_tonno.md) - Estate/meal prep
- ⚡ [Cous Cous con Pollo e Verdure](ricette/pranzi/cous_cous_pollo_verdure.md) - 15 min, una padella

### Cene (8 ricette)
- 🔄 [Salmone al Forno con Patate Dolci](ricette/cene/salmone_forno_patate.md) - Leggera e completa
- 🤖 [Chili con Carne e Fagioli](ricette/cene/chili_con_carne.md) - **TOP Meal Prep!**
- 🤖 [Polpette di Tacchino al Sugo](ricette/cene/polpette_al_sugo.md) - Bimby trita+impasta+cuoce
- 🍳 [Pollo Teriyaki con Verdure](ricette/cene/pollo_teriyaki_verdure.md) - Asiatico veloce
- 🍳 [Frittata di Verdure con Patate](ricette/cene/frittata_verdure.md) - Semplice e veloce
- 🍳 [Merluzzo al Forno con Verdure](ricette/cene/merluzzo_forno_verdure.md) - Mediterraneo
- 🔄 [Tacos di Pollo Speziato](ricette/cene/tacos_pollo.md) - Messicano adattato
- ⚡ [Fagioli e Tonno con Cipolla Rossa](ricette/cene/fagioli_tonno.md) - 5 min, zero fornelli

### Spuntini (6 ricette)
- 🤖 [Energy Balls Proteiche](ricette/spuntini/energy_balls.md) - Bimby 5 min, batch 2 settimane
- 🤖 [Hummus Homemade](ricette/spuntini/hummus_homemade.md) - Bimby 3 min perfetto!
- 🍳 [Frutta Fresca con Frutta Secca](ricette/spuntini/frutta_fresca_secca.md) - Zero prep
- 🤖 [Pane con Burro Arachidi](ricette/spuntini/pane_burro_arachidi.md) - Burro homemade Bimby
- 🤖 [Smoothie Proteico](ricette/spuntini/smoothie_proteico.md) - 3 varianti + prep packs
- ⚡ [Ricotta, Miele e Frutti di Bosco](ricette/spuntini/ricotta_miele_frutti.md) - 2 min

**Legenda**: 🤖 Bimby-ready | 🍳 Tradizionale | 🔄 Adattabile | ⚡ Veloce (pronta in 5-15 minuti, usata nella Settimana B)

---

## 🎯 Caratteristiche Principali

### ✅ Piano Completo e Bilanciato
- Macro calibrati per giorni di riposo e allenamento
- 3 pasti principali + 2 spuntini al giorno
- Due settimane tipo (A e B) da alternare
- Domenica con un pasto libero, il resto della giornata segue il piano
- Deficit moderato per dimagrire senza perdere massa muscolare
- Varietà di sapori durante la settimana

### 🤖 Ottimizzato per Bimby TM31
- Ricette con parametri specifici (velocità, temperatura, tempo)
- Meal prep efficiente: 2-3h domenica = settimana pronta
- Timeline ottimizzata Bimby + forno in parallelo
- Batch cooking automatico

### 🇮🇹 Cucina Italiana + Internazionale
- **Italiana**: Risotto, pasta, polpette, frittata
- **Internazionale**: Curry, poké, burrito bowl, chili, tacos, buddha bowl
- Tutti ingredienti reperibili in Italia
- Adattamenti per palato italiano

### ⚡ Velocità e Praticità
- Ricette 10-30 minuti
- Ricette meal-prep friendly contrassegnate
- Snack grab-and-go
- Sistema contenitori organizzato

### 🌶️ Spezie per Sapore e Sazietà
- Ogni ricetta usa spezie (cumino, paprika, curcuma, curry, cannella)
- Riduce necessità di grassi aggiunti
- Aumenta sazietà senza calorie extra

### ⚠️ Sicurezza Alimentare Garantita
- Ogni ricetta include sezione sicurezza dettagliata
- Temperature di cottura specificate
- Indicatori visivi + temperature
- Conservazione e consumo sicuri
- Vantaggio temperature controllate Bimby

---

## 📅 Esempio Giornata Tipo

<!-- GENERATO:esempio:inizio -->
<!-- Sezione generata da strumenti/genera.py a partire da dati/: non modificarla a mano, cambia i dati e rilancia lo script. -->
### Martedì A (Giorno di Allenamento - 2600 kcal)

| Pasto | Ricetta | Macro |
|---|---|---|
| **Colazione** | [Pancakes Proteici](ricette/colazioni/pancakes_proteici.md) | 670 kcal · 89C · 38P · 16G |
| **Spuntino Mattina** | [Pane con Burro di Arachidi e Banana](ricette/spuntini/pane_burro_arachidi.md) | 350 kcal · 46C · 11P · 12G |
| **Pranzo** | [Pollo al Curry con Riso Basmati](ricette/pranzi/pollo_curry_riso.md) | 736 kcal · 101C · 47P · 15G |
| **Spuntino Pomeriggio** | [Smoothie Proteico](ricette/spuntini/smoothie_proteico.md) | 291 kcal · 35C · 20P · 6G |
| **Cena** | [Salmone al Forno con Patate Dolci](ricette/cene/salmone_forno_patate.md) | 598 kcal · 48C · 38P · 25G |
| **Totale** | | **2645 kcal · 319C · 155P · 74G** |
<!-- GENERATO:esempio:fine -->

---

## 🛒 Lista Spesa

La [lista spesa completa](lista_spesa.md) è calcolata dalle ricette del piano. Gli articoli principali della settimana:

<!-- GENERATO:spesa:inizio -->
<!-- Sezione generata da strumenti/genera.py a partire da dati/: non modificarla a mano, cambia i dati e rilancia lo script. -->
- **Petto di pollo**: 630 g
- **Filetto di salmone**: 270 g
- **Filetto di merluzzo**: 200 g
- **Tonno al naturale (sgocciolato)**: 240 g
- **Carne macinata di tacchino**: 140 g
- **Carne macinata di manzo (90% magra)**: 110 g
- **Uova medie**: 11 uova
- **Yogurt greco 0% grassi**: 1,57 kg
- **Latte parzialmente scremato**: 1,11 kg
- **Proteine in polvere (whey)**: 120 g
- **Riso basmati**: 435 g
- **Pane integrale**: 490 g
- **Banane**: 900 g
<!-- GENERATO:spesa:fine -->

**Budget stimato**: 60-80€ prima settimana | 40-50€ settimane successive

---

## 🥡 Meal Prep - Strategia Domenica

### Timeline di circa 2 ore

**Cosa prepari per la Settimana A** (esattamente ciò che serve al piano):
- ✅ Hummus e energy balls (1 batch ciascuno)
- ✅ Curry di pollo con riso (pranzo Mar)
- ✅ Kit burrito bowl: riso, fagioli, pollo speziato (pranzo Mer)
- ✅ Polpette al sugo (cena Mer)
- ✅ Chili con carne e riso → freezer (cena Gio)
- ✅ Farro → freezer (pranzo Ven)
- ✅ Patate dolci al forno (cena Mar)
- ✅ Smoothie pack e frutta secca porzionata

**Risultato**: 5 pasti principali pronti + 10 spuntini preparati. Il pesce si cucina sempre il giorno stesso. La guida ha anche la versione per la Settimana B.

👉 **[Guida Completa Meal Prep](meal_prep_guide.md)**

---

## 💡 Tips Utili

### Per Iniziare
1. **Settimana 1**: Segui il piano esattamente come indicato
2. **Settimana 2**: Inizia a sostituire 1-2 ricette con preferite
3. **Settimana 3+**: Il piano diventa tuo template personale

### Sostituzioni Rapide
- **Colazioni**: Tutte intercambiabili (macro simili)
- **Proteine**: Pollo ↔ Tacchino | Salmone ↔ Sgombro | Tonno ↔ Pesce fresco
- **Carboidrati**: Riso ↔ Pasta ↔ Quinoa ↔ Farro | Patate ↔ Patate dolci
- **Verdure**: Tutte intercambiabili liberamente!

### Senza Bimby?
Ogni ricetta include metodo tradizionale completo! Il Bimby è un plus per efficienza, non obbligatorio.

### Intolleranze?
- **Lattosio**: Latte/yogurt vegetali
- **Glutine**: Pasta/pane gluten-free, avena certificata
- **Vegano**: Tofu/legumi al posto proteine animali

👉 **[Guida Sostituzioni Completa](guida_consultazione.md#-sostituzioni-e-flessibilità)**

---

## 📱 Come Consultare

### Su Desktop
- **GitHub Web**: Stai già navigando! Clicca sui link
- **Clone locale**: `git clone [url-repo]` → apri con Obsidian/Typora/VS Code

### Su Mobile
- **GitHub Mobile App**: Ottima per consultare in cucina
- **Working Copy** (iOS): Per editing avanzato
- **Obsidian Mobile**: Sync con desktop

### Stampare
- Apri ricetta su GitHub → Print → Salva come PDF
- Stampa ricette più usate per tenerle in cucina

---

## 🤝 Contribuire

Hai miglioramenti, varianti o nuove ricette?

1. Fork del repository
2. Crea branch (`git checkout -b feature/nuova-ricetta`)
3. Commit changes (`git commit -m 'Aggiungi ricetta X'`)
4. Push to branch (`git push origin feature/nuova-ricetta`)
5. Apri Pull Request

---

## 📚 Risorse Extra

### Community Bimby
- [Bimby Italia - Sito Ufficiale](https://www.bimby.it)
- Gruppi Facebook Bimby (cerca "Bimby Ricette Italia")
- App Cookidoo per ricette aggiuntive

### Tracking Macro
- [MyFitnessPal](https://www.myfitnesspal.com)
- [Cronometer](https://cronometer.com)
- [FatSecret](https://www.fatsecret.it)

### Meal Prep Community
- r/MealPrepSunday (Reddit)
- #mealprep #mealprepitalia (Instagram)

---

## ⚖️ Disclaimer

Questo piano è per persone sane con obiettivi fitness generali. Per esigenze specifiche (patologie, allergie multiple, obiettivi agonistici), consulta un nutrizionista professionista.

Le ricette includono informazioni sulla sicurezza alimentare ma è responsabilità dell'utente seguire le corrette pratiche igieniche e di conservazione.

---

## 📄 Licenza

Questo progetto è distribuito con licenza MIT - vedi file [LICENSE](LICENSE) per dettagli.

Puoi usare, modificare e condividere liberamente questo piano alimentare!

---

## ✨ Crediti

- **Piano**: Creato per fitness e salute con approccio pratico italiano
- **Ricette**: Mix di tradizione italiana e cucina internazionale adattata
- **Ottimizzazione Bimby**: Basata su community Bimby Italia e ricettari ufficiali Vorwerk

---

## 📞 Contatti

Hai domande? Apri una [Issue](../../issues) su GitHub!

---

<div align="center">

### 🎉 Buon Appetito e Buon Allenamento! 💪

**Made with ❤️ for healthy eating and Bimby TM31** 🤖

[⬆️ Torna su](#-piano-alimentare-settimanale)

</div>
