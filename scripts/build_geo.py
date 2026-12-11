#!/usr/bin/env python3
"""Converte gli shapefile ISTAT in GeoJSON WGS84 semplificati per il sito.

Uso:  python3 scripts/build_geo.py REGIONI.shp PROVINCE.shp [tolleranza]
Serve: pip install geopandas shapely
Scrive data/geo/regioni.geojson e data/geo/province.geojson.
"""
import os, sys
import geopandas as gpd
import shapely

KEEP = {
    "regioni": ["COD_REG", "DEN_REG"],
    "province": ["COD_REG", "COD_PROV", "DEN_UTS", "DEN_PROV", "SIGLA"],
}

def convert(src, name, tol):
    g = gpd.read_file(src).to_crs(4326)
    g = g[[c for c in KEEP[name] if c in g.columns] + ["geometry"]].copy()
    g["geometry"] = g.geometry.simplify(tol, preserve_topology=True)
    g["geometry"] = g.geometry.apply(lambda x: shapely.set_precision(x, 1e-4))
    dst = f"data/geo/{name}.geojson"
    g.to_file(dst, driver="GeoJSON")
    kb = os.path.getsize(dst) / 1024
    print(f"{dst}: {len(g)} elementi, {kb:.0f} KB" + ("  (troppo pesante: alza la tolleranza)" if kb > 1500 else ""))

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    tol = float(sys.argv[3]) if len(sys.argv) > 3 else 0.002
    os.makedirs("data/geo", exist_ok=True)
    convert(sys.argv[1], "regioni", tol)
    convert(sys.argv[2], "province", tol)
