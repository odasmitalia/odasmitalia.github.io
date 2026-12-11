#!/usr/bin/env python3
"""Controlla che i file in data/ siano JSON validi e abbiano i campi attesi."""
import json, os, sys

REQ = {
    "indicators.json": ["id", "label", "unita", "fonte", "livello_minimo"],
    "values.json": ["indicator_id", "territory_code", "anno", "valore"],
    "eurostat.json": ["geo", "nome", "year", "value"],
    "who.json": ["geo", "nome", "year", "value"],
    "ihme.json": ["geo", "nome", "year", "sex", "value"],
    "nazionale.json": ["id", "label", "valore", "unita", "anno", "fonte", "url"],
    "regioni.json": ["nome", "suicidi", "utenti", "pop"],
    "hbsc.json": ["regione", "sesso", "eta", "valore"],
    "espad.json": ["geo", "nome", "sex", "value"],
    "associazioni.json": ["nome", "tipo", "citta", "sito", "lat", "lon", "verificato"],
}
GEO = {"regioni.geojson": ["COD_REG", "DEN_REG"], "province.geojson": ["COD_PROV", "COD_REG", "DEN_UTS"]}
errors, warns = [], []

def load(p):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        errors.append(f"{p}: JSON non valido ({e})")

for name, keys in REQ.items():
    p = f"data/{name}"
    if not os.path.exists(p):
        warns.append(f"{p}: mancante"); continue
    d = load(p)
    if d is None: continue
    if not isinstance(d, list):
        errors.append(f"{p}: deve essere una lista"); continue
    for i, r in enumerate(d):
        miss = [k for k in keys if k not in r]
        if miss:
            errors.append(f"{p} riga {i}: mancano {', '.join(miss)}"); break
    print(f"{p}: {len(d)} righe")

ind = {r.get("id") for r in (load("data/indicators.json") or [])} if os.path.exists("data/indicators.json") else set()
if os.path.exists("data/values.json"):
    unk = {r.get("indicator_id") for r in (load("data/values.json") or [])} - ind
    if unk: warns.append(f"values.json: indicatori non definiti in indicators.json: {sorted(map(str, unk))}")

for name, keys in GEO.items():
    p = f"data/geo/{name}"
    if not os.path.exists(p):
        warns.append(f"{p}: mancante (la mappa resta spenta)"); continue
    g = load(p)
    if not g: continue
    props = (g.get("features") or [{}])[0].get("properties", {})
    miss = [k for k in keys if k not in props]
    if miss: errors.append(f"{p}: mancano le proprietà {', '.join(miss)}")
    kb = os.path.getsize(p) / 1024
    print(f"{p}: {len(g.get('features', []))} elementi, {kb:.0f} KB")
    if kb > 1500: warns.append(f"{p}: {kb:.0f} KB, oltre 1,5 MB; semplifica con build_geo.py")

for w in warns: print("Attenzione:", w)
for e in errors: print("ERRORE:", e)
sys.exit(1 if errors else 0)
