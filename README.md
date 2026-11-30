# Avionics Analyzer — Tornado Laboratori

All'avvio mostra uno **splash** con il logo Tornado Laboratori; l'**icona** del
software è il fulmine del logo (`assets/icon.png` e `assets/icon.ico`).

Fusione in **un'unica applicazione a schede** di quattro analizzatori/generatori
dedicati su SDR (LibreSDR/ADALM-Pluto via pyadi-iio, USRP via UHD, o Simulatore):

| Scheda | Strumento | Banda | Note |
|--------|-----------|-------|------|
| **ILS** | Localizer / Glideslope (90/150 Hz, DDM/SDM) | 108–335 MHz | invariato |
| **VOR** | radial/bearing (30 Hz var + 9960 Hz rif. FM) | 108–118 MHz | **NUOVO** |
| **MLS** | Microwave Landing System (TRSB, AZ/HAZ/EL/BAZ/DATA) | 5031–5091 MHz | invariato |
| **XPDR** | Transponder Mode A/C e Mode S / ADS-B (tutti i DF) | 1030/1090 MHz | invariato |

Avvio:

```bash
pip install -r requirements.txt
python app.py
```

C'è **una sola radio fisica**: ogni strumento ha sorgente, Start/Stop e generatore
propri, quindi avviane **uno alla volta**. ILS/VOR/MLS lavorano a 1 MSPS (offset
tuning + catena pulita); il transponder a 2.4–20 Msps (rivelazione d'inviluppo PPM).

## La nuova sezione VOR

Stesso impianto dell'ILS (front-end pulito, finestra scorrevole 1 s, maschere,
generatore con tone-delete), ma il fondo scala è il **rilevamento (radial)**:

- **30 Hz variabile**: AM diretta la cui fase ruota con il bearing.
- **Riferimento**: 30 Hz che modula in **FM** (dev ±480 Hz, indice 16) una
  **sottoportante a 9960 Hz**, a sua volta in AM sulla portante (~30%).
- **Bearing = fase(variabile) − fase(riferimento)**; convenzione **CVOR**, con
  selettore **DVOR** (senso invertito) e **offset di calibrazione**.

Misure (Result Summary): **Bearing °**, **30 Hz var %**, **sottoportante 9960 %**
(misurata sull'intera banda FM, non sul solo bin dove J₀(β) la sottostima),
**deviazione FM** e indice, **Ident** (decodifica Morse riusando il modulo dell'ILS).
Display: rosa dei venti con ago al radial, spettro di modulazione fino a ~11 kHz
(marker 30 e 9960), trend e statistiche di stabilità del bearing (σ, pk-pk).

Catena VOR: offset tuning → rimozione spur DC → downconversion → decimazione a
**50 kSPS** (più alta dell'ILS per contenere la 9960) → filtro di canale ~13 kHz →
demod AM d'inviluppo → 30 Hz var via DFT a singolo bin (30 cicli interi/finestra) +
riferimento via **FM-demod della sottoportante** → confronto di fase.

Generatore CVOR/DVOR (loopback/carico fittizio): bearing, profondità 30 Hz e 9960,
deviazione FM, ident, tone-delete su Variabile / Riferimento / Ident, TX ciclico con
protezione di livello (**TX max**).

Round-trip validato in simulazione: bearing entro **±0.12°** su tutto il giro
(CVOR e DVOR), con rumore, spur DC e offset IF; deviazione FM 480 Hz, profondità 30%.

## Struttura del progetto

```
app.py                      launcher a schede (QTabWidget)
instruments/
  ils/   backend, ils_dsp, ils_gen, masks, morse, worker, gui
  vor/   vor_dsp, vor_gen, sim, worker, gui          (NUOVO; riusa ils.backend/masks/morse)
  mls/   backend, mls_dsp, mls_gen, worker, gui
xpdr/    sources, engine, dsp_modes, dsp_spectrum, aircraft, windows,
         windows_tx, interrogator, testset, tx, loopback, xpanel  (transponder, invariato)
```

Ogni strumento è autonomo. ILS, VOR e MLS condividono lo stesso scheletro
(`MainWindow` + worker + backend) e sono incorporati come schede; il transponder è
un'applicazione completa a sé (motore + finestre + generatore) incorporata tramite
`xpdr/xpanel.py`, con la sua cartella su `sys.path` perché i suoi import "a nome"
restino invariati. VOR riusa direttamente `ils.backend` (hardware), `ils.masks`
(maschere/limit line) e `ils.morse` (decoder ident).

## Transponder (riassunto)

Mode S: preambolo (0/1/3.5/4.5 µs) → PPM 1 Mbit/s → 56/112 bit → **DF**, CRC a 24 bit
(0xFFF409), indirizzo ICAO; per **DF17/18** (ADS-B) il campo ME (Type Code →
identificazione, posizione airborne via **CPR** globale/locale, velocità). Mode A/C:
coppia di framing F1/F2 a 20.3 µs → squawk/altitudine. Spettro RF, treno impulsi con
maschere, tabella velivoli, generatore + interrogatore. Demo senza hardware.

⚠ **Trasmettere solo in cavo / carico fittizio / camera schermata** (bande
aeronautiche protette: ILS/VOR VHF, MLS banda C, transponder 1030/1090 MHz).

## Eseguibile Windows (PyInstaller)

Da dentro la cartella `Avio_Suite`, in un ambiente con le dipendenze installate:

```bat
pip install -r requirements.txt pyinstaller
build_exe.bat
```

Oppure il comando completo (one-file, finestra senza console, icona = fulmine,
splash e asset inclusi, moduli del transponder importati per nome):

```bat
pyinstaller --noconfirm --clean --onefile --windowed --name "Avionics Analyzer" ^
  --icon "assets\icon.ico" --paths "xpdr" ^
  --add-data "assets;assets" --add-data "tornado_laboratori_logo.svg;." ^
  --add-data "xpdr\tornado_laboratori_logo.svg;xpdr" ^
  --hidden-import PySide6.QtSvg ^
  --hidden-import sources --hidden-import engine --hidden-import dsp_modes ^
  --hidden-import dsp_spectrum --hidden-import aircraft --hidden-import windows ^
  --hidden-import windows_tx --hidden-import interrogator --hidden-import testset ^
  --hidden-import tx --hidden-import loopback --hidden-import xpanel ^
  --collect-submodules pyqtgraph app.py
```

L'eseguibile finisce in `dist\Avionics Analyzer.exe`. Per le funzioni opzionali del
transponder (decodifica Comm-B BDS, esportazione immagine del frame) installare
prima `pyModeS` e `matplotlib` e aggiungere `--hidden-import pyModeS --collect-all matplotlib`.
Su Linux/macOS sostituire i `;` degli `--add-data` con `:` e togliere i `^`.

