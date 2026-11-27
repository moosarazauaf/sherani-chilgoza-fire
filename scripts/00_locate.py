"""Where and when did the May 2022 Sherani fire burn? Active fires, MODIS burned area and Hansen loss."""
import sys
sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "src")
from common import *
ee = init()
box = ee.Geometry.Rectangle(BOX)
f = ee.ImageCollection("FIRMS").filterDate("2022-04-25", "2022-06-15").filterBounds(box)
print("FIRMS images", f.size().getInfo())
pts = f.map(lambda i: i.select("T21").gt(0).selfMask().set("d", i.date().format("YYYY-MM-dd")))
hist = {}
for img in pts.toList(200).getInfo():
    pass
fc = ee.FeatureCollection(f.map(lambda i: i.select("T21").gt(0).selfMask().toInt().reduceToVectors(geometry=box, scale=1000, geometryType="centroid", maxPixels=1e9).map(lambda ft: ft.set("date", i.date().format("YYYY-MM-dd")))).flatten())
info = fc.getInfo()["features"]
print("fire pixels", len(info))
from collections import Counter
c = Counter(x["properties"]["date"] for x in info); print(sorted(c.items()))
xs = [x["geometry"]["coordinates"][0] for x in info]; ys = [x["geometry"]["coordinates"][1] for x in info]
if xs: print("lon", min(xs), max(xs), "lat", min(ys), max(ys))
ba = ee.ImageCollection("MODIS/061/MCD64A1").filterDate("2022-05-01", "2022-07-01").select("BurnDate").max().gt(0)
print("MCD64A1 burned ha", ee.Image.pixelArea().divide(1e4).updateMask(ba).reduceRegion(ee.Reducer.sum(), box, 500, maxPixels=1e9).getInfo())
h = ee.Image("UMD/hansen/global_forest_change_2024_v1_12")
loss22 = h.select("lossyear").eq(22)
print("Hansen 2022 loss ha", ee.Image.pixelArea().divide(1e4).updateMask(loss22).reduceRegion(ee.Reducer.sum(), box, 30, maxPixels=1e10).getInfo())
print("Hansen treecover2000>=10 ha", ee.Image.pixelArea().divide(1e4).updateMask(h.select("treecover2000").gte(10)).reduceRegion(ee.Reducer.sum(), box, 30, maxPixels=1e10).getInfo())
