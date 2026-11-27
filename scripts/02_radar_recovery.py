"""Independent radar check of the scar, and recovery from 2019 to 2025.

Radar: does Sentinel-1 backscatter change more inside the optical scar than in
unburned land nearby, and more with severity? Recovery: June NDVI each year,
burned against unburned land of the same WorldCover classes within 5 km."""
import json, os, sys
sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "src")
from common import *
ee = init()
OUT = os.path.join(__file__.rsplit("scripts", 1)[0], "outputs")
roi = ee.Geometry.Rectangle([69.85, 31.25, 70.40, 31.72])
dnbr = ee.Image(f"{OUT}/dnbr_corrected.tif") if False else None  # computed again below, not uploaded


def s2nbr(start, end):
    def prep(i):
        scl = i.select("SCL")
        ok = scl.neq(3).And(scl.neq(8)).And(scl.neq(9)).And(scl.neq(10)).And(scl.neq(11))
        r = i.select(["B4", "B8", "B12"]).divide(1e4)
        return r.normalizedDifference(["B8", "B12"]).rename("nbr").addBands(r.normalizedDifference(["B8", "B4"]).rename("ndvi")).updateMask(ok)
    return ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED").filterBounds(roi).filterDate(start, end).filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60)).map(prep).median()


d = s2nbr("2022-04-01", "2022-05-10").select("nbr").subtract(s2nbr("2022-05-25", "2022-06-30").select("nbr")) \
    .subtract(s2nbr("2021-04-01", "2021-05-10").select("nbr").subtract(s2nbr("2021-05-25", "2021-06-30").select("nbr")))
firms = ee.ImageCollection("FIRMS").filterDate("2022-05-10", "2022-05-25").filterBounds(roi).select("T21").max().gt(0).selfMask()
near = firms.unmask(0).focalMax(3000, "circle", "meters").reproject("EPSG:4326", None, 100).gt(0)
burn = d.gt(0.10).And(near)
burn = burn.updateMask(burn.selfMask().connectedPixelCount(100, True).gte(25)).unmask(0)
sev = ee.Image(0).where(burn.And(d.gt(0.10)), 1).where(burn.And(d.gt(0.27)), 2).where(burn.And(d.gt(0.44)), 3)
wc = ee.ImageCollection("ESA/WorldCover/v200").first()
veg = wc.eq(10).Or(wc.eq(20)).Or(wc.eq(30))
ring = burn.Not().And(veg).And(burn.focalMax(5000, "circle", "meters").reproject("EPSG:4326", None, 100))
strata = sev.where(ring.And(sev.eq(0)), 9).updateMask(sev.gt(0).Or(ring)).rename("stratum")  # 9 = unburned control
res = {}


def by_stratum(img, scale):
    r = img.addBands(strata).reduceRegion(ee.Reducer.mean().group(1, "stratum"), roi, scale, maxPixels=1e10, tileScale=4).getInfo()
    return {str(g["stratum"]): round(g["mean"], 4) for g in r["groups"]}


def s1(start, end, pol):
    c = ee.ImageCollection("COPERNICUS/S1_GRD").filterBounds(roi).filterDate(start, end) \
        .filter(ee.Filter.eq("instrumentMode", "IW")).filter(ee.Filter.listContains("transmitterReceiverPolarisation", pol))
    orbit = ee.Number(c.aggregate_array("relativeOrbitNumber_start").reduce(ee.Reducer.mode()))
    c = c.filter(ee.Filter.eq("relativeOrbitNumber_start", orbit))  # one track only: mixing tracks changes the viewing geometry
    return c.select(pol).map(lambda i: ee.Image(10).pow(i.divide(10))).mean().log10().multiply(10), c.size(), orbit


for pol in ("VH", "VV"):
    out = {}
    for y in (2021, 2022):
        pre, npre, orb = s1(f"{y}-04-01", f"{y}-05-10", pol)
        post, npost, _ = s1(f"{y}-05-25", f"{y}-06-30", pol)
        out[str(y)] = {"change_db": by_stratum(post.subtract(pre), 40), "scenes": [npre.getInfo(), npost.getInfo()], "orbit": orb.getInfo()}
    res[f"s1_{pol}"] = out
    print(pol, json.dumps(out), flush=True)

rec = {}
for y in range(2019, 2026):
    rec[str(y)] = by_stratum(s2nbr(f"{y}-06-01", f"{y}-07-15").select("ndvi"), 40)
    print(y, rec[str(y)], flush=True)
res["june_ndvi_by_stratum"] = rec
res["strata"] = {"1": "low severity (dNBR 0.10 to 0.27)", "2": "moderate (0.27 to 0.44)", "3": "high (above 0.44)", "9": "unburned vegetation within 5 km"}
json.dump(res, open(f"{OUT}/radar_recovery.json", "w"), indent=1)
