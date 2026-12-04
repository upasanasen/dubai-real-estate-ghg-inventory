"""Split the change in emissions into three effects with additive LMDI-I.

Identity, per category:  E = N x (C / N) x F
  N = number of customers           (stock effect)
  C / N = MWh per customer          (intensity of use effect)
  F = grid emission factor          (grid effect)
Demand effect = stock effect + intensity effect.

Method: Ang, B.W. (2005), "The LMDI approach to decomposition analysis:
a practical guide", Energy Policy 33, 867-871. The three effects sum to the
total change with no residual.
"""
from pathlib import Path
import importlib.util
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("inv", ROOT / "scripts" / "01_inventory.py")
inv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inv)


def logmean(a, b):
    return np.where(np.isclose(a, b), a, (a - b) / (np.log(a) - np.log(b)))


def decompose(df: pd.DataFrame, y0: int, y1: int, ef_col="ef_primary_tco2e_per_mwh") -> pd.DataFrame:
    rows = []
    for cat, g in df.groupby("category"):
        a = g[g["year"] == y0].iloc[0]
        b = g[g["year"] == y1].iloc[0]
        fa = a[ef_col] if pd.notna(a[ef_col]) else a["ef_primary_tco2e_per_mwh"]
        fb = b[ef_col] if pd.notna(b[ef_col]) else b["ef_primary_tco2e_per_mwh"]
        e0, e1 = a["consumption_mwh"] * fa, b["consumption_mwh"] * fb
        L = float(logmean(e1, e0))
        stock = L * np.log(b["customers"] / a["customers"])
        intensity = L * np.log(b["mwh_per_customer"] / a["mwh_per_customer"])
        grid = L * np.log(fb / fa)
        rows.append(dict(period=f"{y0}-{y1}", category=cat, emissions_start_tco2e=e0,
                         emissions_end_tco2e=e1, change_tco2e=e1 - e0, stock_effect_tco2e=stock,
                         intensity_effect_tco2e=intensity, demand_effect_tco2e=stock + intensity,
                         grid_effect_tco2e=grid, residual_tco2e=(e1 - e0) - (stock + intensity + grid)))
    out = pd.DataFrame(rows)
    tot = out.drop(columns=["period", "category"]).sum()
    tot["period"], tot["category"] = f"{y0}-{y1}", "Residential + Commercial"
    return pd.concat([out, tot.to_frame().T], ignore_index=True)[out.columns]


if __name__ == "__main__":
    df = inv.build()
    years = sorted(df["year"].unique())
    full = decompose(df, years[0], years[-1])
    annual = pd.concat([decompose(df, a, b) for a, b in zip(years[:-1], years[1:])], ignore_index=True)
    annual_alt = pd.concat(
        [decompose(df, a, b, "ef_alternative_tco2e_per_mwh") for a, b in zip(years[:-1], years[1:])],
        ignore_index=True)
    full.to_csv(ROOT / "results" / "decomposition_full_period.csv", index=False)
    annual.to_csv(ROOT / "results" / "decomposition_annual.csv", index=False)
    annual_alt.to_csv(ROOT / "results" / "decomposition_annual_alt_2021_factor.csv", index=False)
    pd.set_option("display.width", 250)
    print(full.round(0).to_string(index=False))
    print(annual[annual.category == "Residential + Commercial"].round(0).to_string(index=False))
    assert abs(pd.to_numeric(full["residual_tco2e"])).max() < 1e-3
