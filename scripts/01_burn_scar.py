"""Burn scar of the May 2022 Sherani fire from Sentinel-2, with a same-season 2021 control
to remove ordinary seasonal change, and every product's view of the same scar."""
import json, os, sys
sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "src")
from common import *
ee = init()
OUT = os.path.join(__file__.rsplit("scripts", 1)[0], "outputs")
roi = ee.Geometry.Rectangle([69.85, 31.25, 70.40, 31.72])
area = ee.Image.pixelArea().divide(1e4)


def s2(start, end):
    def prep(i):
        scl = i.select("SCL")
        ok = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10)).And(scl.neq(11))
        r = i.select(["B4", "B8", "B11", "B12"]).divide(1e4)
        return r.normalizedDifference(["B8", "B12"]).rename("nbr").addBands(r.normalizedDifference(["B8", "B4"]).rename("ndvi")).updateMask(ok)
    return ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(roi).filterDate(start, end).filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60)).map(prep).median()


pre22, post22 = s2("2022-04-01", "2022-05-10"), s2("2022-05-25", "2022-06-30")
pre21, post21 = s2("2021-04-01", "2021-05-10"), s2("2021-05-25", "2021-06-30")
dnbr = pre22.select("nbr").subtract(post22.select("nbr"))
seasonal = pre21.select("nbr").subtract(post21.select("nbr"))
dnbr_c = dnbr.subtract(seasonal).rename("dnbr")  # 2022 drop minus the drop in a fire-free year
# FIRMS detections of 12 to 20 May mark where to look; a 3 km buffer keeps unrelated change out.
firms = ee.ImageCollection("FIRMS").filterDate("2022-05-10", "2022-05-25").filterBounds(roi).select("T21").max().gt(0).selfMask()
near = firms.unmask(0).focalMax(3000, "circle", "meters").reproject("EPSG:4326", None, 100).gt(0)


def scar(th):
    m = dnbr_c.gt(th).And(near).selfMask()
    big = m.connectedPixelCount(100, True).gte(25)  # at least 1 ha of connected 20 m pixels
    return m.updateMask(big)


if "--layers-only" in sys.argv:  # just write the map layers
    import urllib.request
    for name, img in (("dnbr_corrected", dnbr_c.toFloat()), ("scar", scar(0.10).unmask(0).toByte())):
        urllib.request.urlretrieve(img.getDownloadURL({"region": roi, "crs": "EPSG:4326", "scale": 20, "format": "GEO_TIFF"}), f"{OUT}/{name}.tif")
        print("saved", name, flush=True)
    sys.exit(0)

res = {"area_ha_by_threshold": {}}
for th in (0.10, 0.27, 0.44):  # Key and Benson low, moderate-low and moderate-high severity
    a = area.updateMask(scar(th)).reduceRegion(ee.Reducer.sum(), roi, 20, maxPixels=1e10).get("area").getInfo()
    res["area_ha_by_threshold"][str(th)] = round(a or 0, 1)
    print("dNBR >", th, ":", round(a or 0), "ha", flush=True)
burn = scar(0.10)
res["dnbr_seasonal_control_mean"] = round(seasonal.reduceRegion(ee.Reducer.mean(), roi, 60, maxPixels=1e9).get("nbr").getInfo(), 4)

# What else sees this scar?
h = ee.Image("UMD/hansen/global_forest_change_2024_v1_12")
mcd = ee.ImageCollection("MODIS/061/MCD64A1").filterDate("2022-05-01", "2022-07-01").select("BurnDate").max().gt(0)
wc = ee.ImageCollection("ESA/WorldCover/v200").first()
in_scar = lambda img, scale: area.updateMask(burn).updateMask(img).reduceRegion(ee.Reducer.sum(), roi, scale, maxPixels=1e10).get("area").getInfo() or 0
res["scar_ha"] = res["area_ha_by_threshold"]["0.1"]
res["hansen_loss_2022_2023_in_scar_ha"] = round(in_scar(h.select("lossyear").gte(22).And(h.select("lossyear").lte(23)), 20), 1)
res["hansen_treecover2000_ge10_in_scar_ha"] = round(in_scar(h.select("treecover2000").gte(10), 20), 1)
res["hansen_treecover2000_mean_in_scar"] = round(h.select("treecover2000").updateMask(burn).reduceRegion(ee.Reducer.mean(), roi, 30, maxPixels=1e10).get("treecover2000").getInfo(), 1)
res["mcd64a1_in_scar_ha"] = round(in_scar(mcd, 20), 1)
res["mcd64a1_total_roi_ha"] = round(area.updateMask(mcd).reduceRegion(ee.Reducer.sum(), roi, 500, maxPixels=1e10).get("area").getInfo(), 1)
wc_hist = wc.updateMask(burn).reduceRegion(ee.Reducer.frequencyHistogram(), roi, 20, maxPixels=1e10).get("Map").getInfo()
tot = sum(wc_hist.values())
res["worldcover2021_share_in_scar"] = {k: round(v / tot, 3) for k, v in sorted(wc_hist.items(), key=lambda x: -x[1])}
json.dump(res, open(f"{OUT}/burn_scar.json", "w"), indent=1)
print(json.dumps(res, indent=1))

# Layers for the map
reg = roi
for name, img in (("dnbr_corrected", dnbr_c), ("scar", burn.toByte())):
    url = img.getDownloadURL({"region": reg, "crs": "EPSG:4326", "scale": 20, "format": "GEO_TIFF"})
    import urllib.request
    urllib.request.urlretrieve(url, f"{OUT}/{name}.tif")
    print("saved", name)
