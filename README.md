# ODASM Italia

Osservatorio dei dati aperti sulla salute mentale, dalla provincia di Parma a tutta l’Italia. Sito statico (un solo `index.html`, sei viste), pensato per GitHub Pages, con analytics Umami.

## Struttura

```
index.html            sito completo (Panorama, Mappa, Confronti, Criticità, Comunità, Metodo)
stigma.html           pagina sullo stigma tecnologico
404.html, robots.txt, sitemap.xml, .nojekyll
data/                 file JSON letti dal sito (modelli già pronti, quasi tutti vuoti)
data/geo/             confini ISTAT in GeoJSON (da creare)
data_raw/             CSV e shapefile scaricati (non vanno su GitHub)
scripts/              build_geo.py, csv_to_json.py, validate.py
.github/workflows/    pubblicazione automatica su GitHub Pages
```

## Pubblicare su GitHub Pages

1. Crea un repository (per esempio `odasm-italia`) e carica tutti i file, comprese le cartelle nascoste `.github` e il file `.nojekyll`.
2. In Settings, Pages, scegli come sorgente GitHub Actions.
3. A ogni push sul ramo `main` il workflow controlla i dati con `validate.py` e pubblica il sito.

## Da sostituire prima della pubblicazione

- In `index.html`, nello script Umami: `data-website-id` (dalla dashboard Umami, dopo aver aggiunto il sito) e `data-domains` (per esempio `utente.github.io`).
- In `index.html`: l’indirizzo email `INSERISCI-EMAIL` nel link di segnalazione.
- In `robots.txt` e `sitemap.xml`: `INSERISCI-UTENTE` con il tuo nome utente GitHub.
- Numeri di ascolto nella vista Criticità (oggi c’è solo il 112): inseriscili dopo averli verificati.
- Licenza dei contenuti nel footer (oggi “da definire”).

Umami conta le visite alle viste tramite l’evento `view`; gli altri eventi sono `indicator_change`, `year_change`, `drilldown`, `csv_download`, `source_toggle`, `year_range_change`, `filter_age`, `filter_sex`, `filter_type`, `association_open`, `report_error_click`.

## Cosa contengono già i dati

- **Mappe (complete):** `data/geo/regioni.geojson` (20 regioni, 311 KB) e `province.geojson` (110 province, 632 KB), con codici ISTAT (`COD_REG`, `COD_PROV`; Parma = 34). Derivati dal repository GitHub openpolis/geojson-italy e semplificati: controlla la licenza e, per i confini ufficiali aggiornati (le province sarde sono cambiate di recente), sostituiscili con quelli ISTAT tramite `build_geo.py`.
- **`ihme.json` (completo, ma vecchio):** tassi di suicidio standardizzati per età, maschi e femmine, 40 paesi europei, 2000-2017 (IHME GBD 2019, ripubblicato da Our World in Data). Sono stime, non dati Eurostat. I dati GBD hanno condizioni d'uso proprie (uso non commerciale): verificale prima di pubblicare.
- **`eurostat.json` (parziale):** solo UE27 (2011, 2021, 2022) e Italia 2021 (5,9, da verificare). Per la classifica completa scarica `hlth_cd_asdr2` e converti con `csv_to_json.py`.
- **`values.json` e `regioni.json` (parziali):** utenti SISM 2023 per 10.000 adulti solo per Liguria (325,9) e Marche (108,5), i valori estremi riportati dal Rapporto Salute Mentale 2023. Italia 169,5, Abruzzo senza dati. Le altre regioni vanno prese dalla tabella del Rapporto.
- **`hbsc.json`, `espad.json` (minimi):** pochi dati nazionali ISS e ESPAD; due valori HBSC sono approssimati dal testo e marcati nel campo `nota`.
- **`nazionale.json` (completo):** 7 indicatori nazionali Istat dalla pagina della Giornata mondiale della salute mentale 2025 (indice SF-36, professionisti, ricoveri, decessi per suicidio 2022: 3.874). Licenza CC BY: la fonte è citata in pagina. Sono mostrati nel Panorama.
- **`who.json`:** vuoto (i server OMS non erano raggiungibili).
- **`associazioni.json`:** sedi di Progetto Itaca con coordinate al centro della città, non all’indirizzo della sede; tutte da verificare.
- **Suicidi 2021 per regione (completo):** tassi grezzi Istat per 100.000 (regione di evento) presi dall’Annuario statistico della Valle d’Aosta 2025, tavola 5.5. Alimentano la mappa e, con gli utenti SISM, i due punti del grafico a dispersione.
- **Mancano:** suicidi per provincia e standardizzati per età, e HBSC per regione.

## Preparare i dati

Il sito non inventa numeri: dove un file è vuoto o manca, mostra “dato non disponibile”.

**Confini (una volta sola)**

1. Scarica da ISTAT gli shapefile generalizzati di regioni e province: https://www.istat.it/classificazione/confini-delle-unita-amministrative-a-fini-statistici/
2. `pip install geopandas shapely`
3. `python3 scripts/build_geo.py data_raw/REGIONI.shp data_raw/PROVINCE.shp`

I file devono restare sotto 1,5 MB: se serve, alza la tolleranza (terzo argomento, per esempio `0.004`).

**Indicatori e confronti**

Salva i dati scaricati come CSV in `data_raw/`, poi convertili:

```
python3 scripts/csv_to_json.py data_raw/eurostat.csv data/eurostat.json --num value --int year
python3 scripts/csv_to_json.py data_raw/sism.csv data/values.json --num valore --int anno
```

Le colonne devono avere i nomi del formato descritto nella vista Metodo (per esempio `geo, nome, year, sex, value` per Eurostat). Le celle vuote diventano `null`.

Per `values.json`, `territory_code` è il codice ISTAT del territorio (`COD_REG` per le regioni, `COD_PROV` per le province) e `indicator_id` deve esistere in `indicators.json`. Gli indicatori con `livello_minimo: "regione"` non vengono colorati a livello provinciale.

**Associazioni**

`data/associazioni.json` contiene le sedi di Progetto Itaca emerse da fonti pubbliche, tutte con `verificato: "no"`, senza coordinate. Controlla l’elenco sul sito ufficiale della Fondazione (le fonti indicano 17 o 18 sedi), aggiungi indirizzo e `lat`/`lon` (per esempio da OpenStreetMap), poi imposta `verificato: "si"`.

## Prove in locale

```
python3 -m http.server 8000
```

e apri http://localhost:8000. Il browser blocca la lettura dei file da `file://`.

## Controlli prima del rilascio

- `python3 scripts/validate.py` senza errori.
- Ogni numero confrontato con la fonte originale; fonte e anno corretti in `indicators.json`.
- Mappa, filtri e CSV provati su telefono (360 px) e con la sola tastiera.
- Tono delle pagine su suicidio e giovani riletto: nessun dettaglio sui metodi, nessuna causa attribuita ai social.
- Contatti e siti delle associazioni controllati uno per uno.

## Fonti

ISTAT (confini, cause di morte), Ministero della Salute (SISM), Eurostat (`hlth_cd_asdr2`), OMS (Global Health Observatory), ISS (HBSC 2022), CNR-IFC ed EUDA (ESPAD).

## Pagina stigma.html

La pagina usa solo dati citati in chiaro. Il caso di Parma (7 suicidi su circa 35 l’anno con assistenza pregressa) è del 2024, dal Report DAISM-DP AUSL Parma (odasmpr.github.io): verifica la definizione di “in carico” prima di pubblicare.

## Dominio odasm.it e Parma su parma.odasm.it

**Sito nazionale (questo repository), odasm.it**

1. In Settings, Pages, imposta Custom domain `odasm.it` (il file `CNAME` è già nel repository) e attiva Enforce HTTPS.
2. Nel DNS del dominio: quattro record A per `odasm.it` verso 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153, e un CNAME `www` verso `<utente>.github.io`.
3. Facoltativo ma consigliato: verifica il dominio in GitHub (Settings personali, Pages, Add a domain) con il record TXT richiesto.

**Osservatorio di Parma, parma.odasm.it**

1. Nel DNS aggiungi un CNAME `parma` verso `odasmpr.github.io`.
2. Nel repository `odasmpr.github.io`: Settings, Pages, Custom domain `parma.odasm.it`, poi Enforce HTTPS. Il vecchio indirizzo github.io reindirizza automaticamente al nuovo.
3. Se i due repository sono dello stesso account, il sito nazionale resta su odasm.it perché ha un dominio proprio.
4. Dopo l’attivazione, i pulsanti di `parma.html` funzionano. Fino ad allora cambia `https://parma.odasm.it` in `https://odasmpr.github.io` nei due link.

**Umami:** `data-domains` contiene già `odasm.it`, `www.odasm.it` e `parma.odasm.it`; se usi due ID separati, mettine uno per sito.

**Licenze:** il sito di Parma si dichiara CC BY-NC-SA 4.0 nel testo e CC BY 4.0 nel footer: uniformalo. Il footer di questo sito dice ancora "da definire", e i dati IHME hanno condizioni non commerciali.

## Effetto rete (net.js)

Sfondo animato con parole della salute mentale, incluso in tutte le pagine con `<script defer src="net.js"></script>`. In cima al file puoi cambiare l’elenco `WORDS`, i colori `COLORS` e la distanza dei collegamenti `LINK`. Con `prefers-reduced-motion` l’animazione è ferma, si ferma anche quando la scheda è nascosta, e non compare in stampa. L’elenco non contiene volutamente la parola “suicidio”.

## Logo

`assets/logo-odasm.png` (grande, usato come filigrana centrale fissa a opacità 13%) e `assets/logo-odasm-sm.png` (nell’intestazione, link alla home, e come icona della scheda). Per cambiare l’intensità della filigrana modifica `opacity` in `body::before`; per toglierla elimina quella regola.
