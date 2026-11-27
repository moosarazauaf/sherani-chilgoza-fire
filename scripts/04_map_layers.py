"""Backdrop layers for the published map: a hillshade and the MODIS active-fire detections of 12 to 20 May 2022."""
import json, os, sys, urllib.request
sys.path.insert(0, __file__.rsplit("scripts", 1)[0] + "src")
from common import *
ee = init()
OUT = os.path.join(__file__.rsplit("scripts", 1)[0], "outputs")
roi = ee.Geometry.Rectangle([69.85, 31.25, 70.40, 31.72])
dem = ee.ImageCollection("COPERNICUS/DEM/GLO30").filterBounds(roi).select("DEM").mosaic().setDefaultProjection("EPSG:4326", None, 30)
hs = ee.Terrain.hillshade(dem).rename("hs")
urllib.request.urlretrieve(hs.getDownloadURL({"region": roi, "crs": "EPSG:4326", "scale": 30, "format": "GEO_TIFF"}), f"{OUT}/hillshade.tif")
f = ee.ImageCollection("FIRMS").filterDate("2022-05-10", "2022-06-10").filterBounds(roi)
fc = ee.FeatureCollection(f.map(lambda i: i.select("T21").gt(0).selfMask().toInt().reduceToVectors(geometry=roi, scale=1000, geometryType="centroid", maxPixels=1e9)
                               .map(lambda ft: ft.set("date", i.date().format("YYYY-MM-dd")))).flatten())
json.dump(fc.getInfo(), open(f"{OUT}/firms_points.geojson", "w"))
print("ok", os.path.getsize(f"{OUT}/hillshade.tif"))
