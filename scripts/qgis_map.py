# Headless QGIS: python-qgis-ltr.bat sherani_map.py
import os, sys
from qgis.core import QgsApplication
app = QgsApplication([], False)
app.initQgis()
exec(open(r"C:/Users/Moosa/OneDrive/Desktop/moosarazauaf.github.io/scripts/qgis/study_maps.py", encoding="utf8").read())
D = r"C:/Users/Moosa/OneDrive/Desktop/GIS_RS/06_Forest_Fire/sherani-chilgoza-fire/outputs/"
F = r"C:/Users/Moosa/OneDrive/Desktop/GIS_RS/06_Forest_Fire/sherani-chilgoza-fire/figures/"

hs = _add(QgsRasterLayer(D + "hillshade.tif", "Hillshade"))
ren = QgsSingleBandGrayRenderer(hs.dataProvider(), 1)
ce = QgsContrastEnhancement(hs.dataProvider().dataType(1))
ce.setContrastEnhancementAlgorithm(QgsContrastEnhancement.StretchToMinimumMaximum)
ce.setMinimumValue(60)
ce.setMaximumValue(255)
ren.setContrastEnhancement(ce)
hs.setRenderer(ren)
hs.renderer().setOpacity(0.55)

sev = raster(D + "severity.tif", "Burn severity", classes=[
    (1, "#f2c14e", "Low (dNBR 0.10 to 0.27): 2,670 ha"),
    (2, "#d4602a", "Moderate (0.27 to 0.44): 1,149 ha"),
    (3, "#7a1f0e", "High (above 0.44): 168 ha")])

pts = _add(QgsVectorLayer(D + "firms_points.geojson", "MODIS active fire, 12 May to 6 June 2022", "ogr"))
pts.setRenderer(QgsSingleSymbolRenderer(QgsMarkerSymbol.createSimple({"name": "triangle", "color": "#111111", "outline_color": "#ffffff", "outline_width": "0.3", "size": "3"})))

study_map("sherani_fire", [{"layers": [pts, sev, hs], "label": "Burn severity of the May 2022 fire, Shinghar chilgoza forest, Sherani"}],
          [(sev, "Burned land, Sentinel-2 (3,987 ha)"), (pts, "MODIS active fire, 12 May to 6 June 2022")],
          QgsRectangle(69.88, 31.28, 70.17, 31.56), F + "fig1_burn_severity.png",
          credit="Sentinel-2 dNBR, April to early May against late May to June 2022, minus the same-season change in 2021; burned pixels within 4 km of a 12 to 24 May active-fire detection, in patches of 1 ha or more. Hillshade from Copernicus DEM GLO-30. Projection: UTM, WGS 84; graticule in degrees.",
          grid=0.05, prec=2, seg_km=2, background="#f4f2ec")
app.exitQgis()
