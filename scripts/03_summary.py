"""Collect the reported numbers and draw the two charts.

Run: uv run --no-project --with matplotlib --with numpy python scripts/03_summary.py
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, FIG = os.path.join(ROOT, "outputs"), os.path.join(ROOT, "figures")
b = json.load(open(f"{OUT}/burn_scar.json"))
r = json.load(open(f"{OUT}/radar_recovery.json"))
NAMES = {"1": "Low severity", "2": "Moderate", "3": "High"}
R = {"burned_ha": b["area_ha_by_threshold"], "hansen_loss_in_scar_ha": b["hansen_loss_2022_2023_in_scar_ha"],
     "hansen_treecover2000_mean_in_scar_pct": b["hansen_treecover2000_mean_in_scar"], "mcd64a1_in_scar_ha": b["mcd64a1_in_scar_ha"],
     "worldcover_2021_in_scar": b["worldcover2021_share_in_scar"]}

# Radar: 2022 change in each severity class minus the change on unburned land, against the same in fire-free 2021.
R["radar_excess_db"] = {pol: {y: {NAMES[k]: round(r[f"s1_{pol}"][y]["change_db"][k] - r[f"s1_{pol}"][y]["change_db"]["9"], 2) for k in NAMES}
                              for y in ("2021", "2022")} for pol in ("VV", "VH")}

# Recovery: how far each burned class sits above unburned land, against its pre-fire (2019 to 2021) margin.
nd = r["june_ndvi_by_stratum"]
years = sorted(nd)
gap = {k: {y: nd[y][k] - nd[y]["9"] for y in years} for k in NAMES}
pre = {k: float(np.mean([gap[k][y] for y in ("2019", "2020", "2021")])) for k in NAMES}
R["ndvi_margin_over_unburned"] = {NAMES[k]: {"pre_fire_mean": round(pre[k], 3), **{y: round(gap[k][y], 3) for y in years if y >= "2022"}} for k in NAMES}
R["ndvi_margin_lost_by_2025"] = {NAMES[k]: round(pre[k] - gap[k]["2025"], 3) for k in NAMES}
json.dump(R, open(f"{OUT}/results.json", "w"), indent=1)
print(json.dumps(R, indent=1))

plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11})
INK, GRID = "#111111", "#e4e4df"
COL = {"1": "#e9a23b", "2": "#d4602a", "3": "#8e2a14"}

fig, ax = plt.subplots(figsize=(10, 5.6), dpi=200)
for k in NAMES:
    ys = [gap[k][y] for y in years]
    ax.plot([int(y) for y in years], ys, color=COL[k], lw=2, marker="o", ms=5, label=NAMES[k])
ax.axhline(0, color="#777", lw=0.8)
ax.axvspan(2021.6, 2022.4, color="#f3d9cf", zorder=0)
ax.text(2022, ax.get_ylim()[1] * 0.92, "Fire, May 2022", ha="center", fontsize=10, color="#8e2a14")
ax.set_ylabel("June NDVI above unburned land within 5 km")
ax.set_xticks(range(2019, 2026))
ax.yaxis.grid(True, color=GRID)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, title="Burned land, by\nSentinel-2 dNBR class", loc="upper left", bbox_to_anchor=(1.01, 1))
fig.tight_layout()
fig.savefig(f"{FIG}/fig2_recovery.png", facecolor="white")

fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
x = np.arange(3)
for i, (y, c) in enumerate((("2021", "#9aa39d"), ("2022", "#8e2a14"))):
    v = [R["radar_excess_db"]["VV"][y][NAMES[k]] for k in NAMES]
    ax.bar(x + (i - 0.5) * 0.38, v, 0.36, color=c, label=f"{y} ({'no fire' if y == '2021' else 'fire year'})")
ax.axhline(0, color="#777", lw=0.8)
ax.set_xticks(x, [NAMES[k] for k in NAMES])
ax.set_ylabel("Sentinel-1 VV change minus unburned land (dB)")
ax.yaxis.grid(True, color=GRID)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(f"{FIG}/fig3_radar_check.png", facecolor="white")
print("figures written")
