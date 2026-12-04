"""Charts for the README and the portfolio page. Static PNG, light surface."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "results" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
BLUE, ORANGE, AQUA, INK, MUTED, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GRID,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.grid": True, "axes.grid.axis": "y",
                     "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "figure.dpi": 160, "savefig.bbox": "tight"})

inv = pd.read_csv(ROOT / "results" / "inventory_by_category.csv")
res = inv[inv.category == "Residential"].set_index("year")
com = inv[inv.category == "Commercial"].set_index("year")
years = res.index.tolist()


def title(ax, t, sub):
    ax.set_title(t, loc="left", fontsize=12, fontweight="bold", pad=22)
    ax.text(0, 1.03, sub, transform=ax.transAxes, fontsize=9, color=MUTED)


# 1 Emissions by category
fig, ax = plt.subplots(figsize=(8, 4.4))
r, c = res.emissions_tco2e / 1e6, com.emissions_tco2e / 1e6
ax.bar(years, c, 0.62, color=ORANGE, label="Commercial", edgecolor="white", linewidth=1.5)
ax.bar(years, r, 0.62, bottom=c, color=BLUE, label="Residential", edgecolor="white", linewidth=1.5)
for y in years:
    ax.text(y, c[y] + r[y] + 0.25, f"{c[y] + r[y]:.1f}", ha="center", fontsize=9)
ax.set_xticks(years); ax.set_ylabel("MtCO2e"); ax.set_ylim(0, 22)
ax.legend(frameon=False, ncol=2, loc="upper left", bbox_to_anchor=(0, 0.99))
title(ax, "Scope 2 electricity emissions, Dubai residential and commercial customers",
      "Consumption x DEWA grid emission factor of the same year. 2021 uses DEWA's restated factor.")
fig.savefig(FIG / "01_emissions_by_category.png"); plt.close(fig)

# 2 Grid factor
ef = pd.read_csv(ROOT / "data" / "grid_emission_factors.csv").set_index("year")
fig, ax = plt.subplots(figsize=(8, 4))
ax.plot(ef.index, ef.ef_primary_tco2e_per_mwh, color=AQUA, lw=2, marker="o", ms=6,
        markeredgecolor="white", markeredgewidth=1.5)
ax.plot([2021], [ef.loc[2021, "ef_alternative_tco2e_per_mwh"]], marker="o", ms=8, mfc="white",
        mec=AQUA, mew=2, ls="none")
ax.annotate("2021 as first published: 0.4010", (2021, 0.4010), (2021.15, 0.392), fontsize=9, color=MUTED)
ax.annotate("2021 restated: 0.4293", (2021, 0.4293), (2021.15, 0.4315), fontsize=9, color=MUTED)
for y in (2017, 2025):
    ax.annotate(f"{ef.loc[y, 'ef_primary_tco2e_per_mwh']:.4f}", (y, ef.loc[y, "ef_primary_tco2e_per_mwh"]),
                (0, 9), textcoords="offset points", ha="center", fontsize=9)
ax.set_xticks(ef.index); ax.set_ylim(0.36, 0.45); ax.set_ylabel("tCO2e per MWh")
title(ax, "DEWA grid emission factor for electricity", "As published by DEWA. The axis does not start at zero.")
fig.savefig(FIG / "02_grid_emission_factor.png"); plt.close(fig)

# 3 Decomposition waterfall
d = pd.read_csv(ROOT / "results" / "decomposition_full_period.csv")
t = d[d.category == "Residential + Commercial"].iloc[0]
steps = [("2017\nemissions", t.emissions_start_tco2e, "total"), ("More\ncustomers", t.stock_effect_tco2e, "up"),
         ("Use per\ncustomer", t.intensity_effect_tco2e, "up"), ("Cleaner\ngrid", t.grid_effect_tco2e, "down"),
         ("2025\nemissions", t.emissions_end_tco2e, "total")]
fig, ax = plt.subplots(figsize=(8, 4.4)); run = 0
for i, (lab, v, kind) in enumerate(steps):
    v = v / 1e6
    if kind == "total":
        ax.bar(i, v, 0.6, color="#8a8a8a"); top = v; run = v; txt = f"{v:.2f}"
    else:
        ax.bar(i, v, 0.6, bottom=run, color=ORANGE if v > 0 else AQUA); top = max(run, run + v); run += v
        txt = f"{v:+.2f}"
    ax.text(i, top + 0.3, txt, ha="center", fontsize=10)
ax.set_xticks(range(len(steps))); ax.set_xticklabels([s[0] for s in steps]); ax.set_ylabel("MtCO2e"); ax.set_ylim(0, 24)
title(ax, "What moved emissions between 2017 and 2025", "Additive LMDI decomposition, residential and commercial together")
fig.savefig(FIG / "03_decomposition_2017_2025.png"); plt.close(fig)

# 4 Use per customer, indexed
fig, ax = plt.subplots(figsize=(8, 4))
for s, col, name in ((res, BLUE, "Residential"), (com, ORANGE, "Commercial")):
    idx = s.mwh_per_customer / s.mwh_per_customer.iloc[0] * 100
    ax.plot(years, idx, color=col, lw=2, marker="o", ms=6, markeredgecolor="white", markeredgewidth=1.5, label=name)
    ax.annotate(f"{name}  {idx.iloc[-1]:.0f}", (years[-1], idx.iloc[-1]), (8, -3), textcoords="offset points", fontsize=9)
ax.axhline(100, color=MUTED, lw=0.8); ax.set_xticks(years); ax.set_xlim(2016.6, 2026.6)
ax.set_ylabel("Index, 2017 = 100"); ax.legend(frameon=False, loc="lower left")
title(ax, "Electricity use per customer", "MWh per customer account, indexed to 2017")
fig.savefig(FIG / "04_use_per_customer_index.png"); plt.close(fig)
print("charts written")
