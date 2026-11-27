"""The burn scar of record, rebuilt from the exported dNBR layer so anyone can repeat it
without Earth Engine, with its sensitivity to the two choices that set its size:
the dNBR threshold and the search distance around active-fire detections.

Run: uv run --no-project --with rasterio --with numpy --with scipy python scripts/05_scar_local.py
"""
import json, os
import numpy as np
import rasterio
from scipy import ndimage

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
d = rasterio.open(f"{OUT}/dnbr_corrected.tif")
a, T = d.read(1), d.transform
pts = [f["geometry"]["coordinates"] for f in json.load(open(f"{OUT}/firms_points.geojson"))["features"]
       if "2022-05-10" <= f["properties"]["date"] <= "2022-05-24"]
rows, cols = np.indices(a.shape)
lon, lat = T.c + (cols + 0.5) * T.a, T.f + (rows + 0.5) * T.e
km_lon = 111.32 * np.cos(np.radians(31.5))
dist = np.full(a.shape, np.inf)
for x, y in pts:
    dist = np.minimum(dist, np.hypot((lon - x) * km_lon, (lat - y) * 111.32))
px_ha = abs(T.a * T.e) * 111320 * 111320 * np.cos(np.radians(31.5)) / 1e4


def scar(th, km):
    b = (a > th) & (dist <= km)
    lab, n = ndimage.label(b, structure=np.ones((3, 3)))
    size = ndimage.sum(b, lab, range(1, n + 1))
    return np.isin(lab, np.where(size * px_ha >= 1.0)[0] + 1)  # patches of at least 1 ha


RADIUS, TH = 4.0, (0.10, 0.27, 0.44)  # 4 km: a 1 km fire pixel's footprint plus 3 km
sens = {f"{km} km": {str(t): round(float(scar(t, km).sum() * px_ha)) for t in TH} for km in (2.0, 3.0, 4.0, 5.0, 6.0)}
burn = scar(TH[0], RADIUS)
sev = np.zeros(a.shape, "uint8")
sev[burn & (a > TH[0])] = 1
sev[burn & (a > TH[1])] = 2
sev[burn & (a > TH[2])] = 3
p = d.profile
p.update(dtype="uint8", nodata=0, count=1, compress="deflate")
with rasterio.open(f"{OUT}/severity.tif", "w", **p) as w:
    w.write(sev, 1)
area = {"low": round(float((sev == 1).sum() * px_ha)), "moderate": round(float((sev == 2).sum() * px_ha)),
        "high": round(float((sev == 3).sum() * px_ha)), "total": round(float((sev > 0).sum() * px_ha))}
out = {"active_fire_points": len(pts), "radius_km": RADIUS, "area_ha": area, "sensitivity_ha_by_radius_and_threshold": sens}
json.dump(out, open(f"{OUT}/scar_local.json", "w"), indent=1)
print(json.dumps(out, indent=1))
