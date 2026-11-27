# The 2022 Sherani chilgoza forest fire, measured from orbit

In May 2022 a fire burned for about two weeks through the Shinghar chilgoza pine (*Pinus gerardiana*) forest in Sherani District, Balochistan, one of the largest stands of this species anywhere. Published estimates of the damage disagree, and the standard global forest-loss map does not record the fire at all. This study measures the burned area with Sentinel-2, checks it independently with Sentinel-1 radar, and follows the forest for three years afterwards.

![Burn severity](figures/fig1_burn_severity.png)

## Results

| | |
|---|---|
| Burned land (Sentinel-2 dNBR, seasonal control removed) | **3,987 ha**: 2,670 ha low, 1,149 ha moderate, 168 ha high severity |
| Moderate or high severity, across every search distance tested | 1,130 to 1,270 ha (IUCN reported 1,542 ha) |
| Hansen Global Forest Change, loss in 2022 and 2023 inside the scar | **0.3 ha** |
| Why Hansen misses it | mean tree cover in 2000 of 2.5% inside the scar; ESA WorldCover 2021 calls 57% of it shrubland, 30% grassland and 12% tree cover |
| MODIS MCD64A1 burned area inside the scar | 2,999 ha |
| Sentinel-1 VV change above unburned land, low / moderate / high severity | +0.33 / +0.54 / +0.89 dB in 2022, against -0.07 / -0.12 / -0.14 dB in fire-free 2021 |
| June NDVI margin over unburned land, high severity, before the fire and in 2025 | 0.234 before; 0.092 in 2025, still falling |

1. **The open chilgoza woodland is not "forest" to global maps.** Its canopy is too sparse for the tree-cover thresholds behind Hansen's loss layer, so a fire that damaged roughly a thousand hectares of pine at moderate or high severity appears as no loss. Statistics built on that layer, national forest-loss totals included, leave such fires out.
2. **Radar confirms the scar on its own.** Sentinel-1 backscatter rose more the more severe the burn, and showed no such gradient in the same weeks of 2021.
3. **No recovery after three years.** Before the fire, the most severely burned stands were greener than unburned land nearby by 0.23 NDVI. After a partial rebound in 2023, which is likely ground cover rather than trees, that margin has shrunk every year and stood at 0.09 in 2025.

![Recovery](figures/fig2_recovery.png)

![Radar check](figures/fig3_radar_check.png)

## Method

- **Burn scar.** Sentinel-2 surface reflectance with SCL cloud masking. Median NBR for 1 April to 10 May and 25 May to 30 June 2022, and the same windows in 2021. The 2022 drop minus the 2021 drop (dNBR) removes the ordinary early-summer decline. Severity classes follow Key and Benson (2006): 0.10, 0.27, 0.44. Burned pixels must lie within 4 km of a MODIS active-fire detection from 12 to 24 May (1 km fire pixel plus 3 km) and form patches of at least 1 ha. `scripts/05_scar_local.py` rebuilds the scar offline from the exported dNBR layer, with area for search distances of 2 to 6 km.
- **Radar.** Sentinel-1 GRD, one relative orbit (5) only, the same pre and post windows, change in mean backscatter per severity class minus the change on unburned shrub, grass and tree land within 5 km, in 2022 and in 2021.
- **Recovery.** June to mid-July median NDVI each year from 2019 to 2025, burned classes against the same unburned control.
- **Other products.** Hansen Global Forest Change v1.12, MODIS MCD64A1 (Collection 6.1), ESA WorldCover v200.

The radar, recovery and product comparisons use the Earth Engine scar (4,456 ha, `scripts/01_burn_scar.py`, a slightly wider search zone). The map and headline area use the offline scar of record (3,987 ha).

## Limits

- No field data. Severity is a spectral index, not measured tree mortality.
- The low-severity margin depends on the search distance: 2,085 to 4,646 ha at the 0.10 threshold for 2 to 6 km. The moderate-or-worse core is stable at 1,130 to 1,270 ha.
- NDVI cannot separate surviving pines from grass and shrub regrowth; the 2023 rebound is probably the latter.
- A biomass-change estimate was not possible: the ESA CCI biomass series available in Earth Engine ends before 2022.

## Running

Earth Engine scripts (`00`, `01`, `02`, `04`) use a service account set up as in `src/common.py`. Then:

```
uv run --no-project --with rasterio --with numpy --with scipy python scripts/05_scar_local.py
uv run --no-project --with matplotlib --with numpy python scripts/03_summary.py
```

The map is drawn in QGIS 3.40 with `scripts/qgis_map.py`. All reported numbers are in `outputs/`.

## Sources

- Key, C. H., and Benson, N. C. (2006). Landscape assessment: ground measure of severity, the Composite Burn Index; and remote sensing of severity, the Normalized Burn Ratio. USDA Forest Service RMRS-GTR-164-CD.
- Hansen, M. C., et al. (2013). High-resolution global maps of 21st-century forest cover change. Science 342, 850 to 853.
- Giglio, L., et al. (2018). The Collection 6 MODIS burned area mapping algorithm and product. Remote Sensing of Environment 217, 72 to 85.
- Zanaga, D., et al. (2022). ESA WorldCover 10 m 2021 v200. https://doi.org/10.5281/zenodo.7254221
- The Third Pole (Dialogue Earth), 2022: reporting of the IUCN damage estimate (1,542 ha).

## Licence

Code under the MIT licence; input datasets keep their own licences.
