#!/usr/bin/env python3
"""Converte un CSV (da data_raw/) nel JSON atteso dal sito.

Uso:  python3 scripts/csv_to_json.py data_raw/x.csv data/x.json --num value --int year
- --num: colonne numeriche (virgola decimale e note tipo "12.3 p" gestite; vuoto o ":" diventa null)
- --int: colonne intere (anno, età)
Le celle vuote diventano null: nessun valore viene inventato.
"""
import argparse, csv, json, re

def num(v):
    v = (v or "").strip()
    if v in ("", ":", "n.d.", "NA", "null"):
        return None
    if "," in v:
        v = v.replace(".", "").replace(",", ".")
    m = re.match(r"-?\d+(\.\d+)?", v)
    return float(m.group()) if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("dst")
    ap.add_argument("--num", default=""); ap.add_argument("--int", default="")
    a = ap.parse_args()
    N = [c for c in a.num.split(",") if c]; I = [c for c in a.int.split(",") if c]
    with open(a.src, newline="", encoding="utf-8-sig") as f:
        sample = f.read(4096); f.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,\t")
        except csv.Error:
            dialect = csv.excel
        rows = []
        for r in csv.DictReader(f, dialect=dialect):
            o = {}
            for k, v in r.items():
                k = (k or "").strip()
                if k in N:
                    o[k] = num(v)
                elif k in I:
                    x = num(v); o[k] = int(x) if x is not None else None
                else:
                    o[k] = (v or "").strip() or None
            rows.append(o)
    with open(a.dst, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print(f"{a.dst}: {len(rows)} righe")

main()
