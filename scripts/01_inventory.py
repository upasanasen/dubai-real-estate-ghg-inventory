"""Scope 2 electricity inventory for Dubai residential and commercial customers.

Emissions (tCO2e) = consumption (MWh) x DEWA grid emission factor (tCO2e/MWh),
using the factor DEWA published for the same year.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = ["Residential", "Commercial"]


def build() -> pd.DataFrame:
    cons = pd.read_csv(ROOT / "data" / "consumption_by_category.csv")
    ef = pd.read_csv(ROOT / "data" / "grid_emission_factors.csv")
    df = cons[cons["category"].isin(CATEGORIES)].merge(
        ef[["year", "ef_primary_tco2e_per_mwh", "ef_alternative_tco2e_per_mwh"]], on="year"
    )
    df["consumption_mwh"] = df["consumption_gwh"] * 1000
    df["emissions_tco2e"] = df["consumption_mwh"] * df["ef_primary_tco2e_per_mwh"]
    df["emissions_alt_tco2e"] = df["consumption_mwh"] * df["ef_alternative_tco2e_per_mwh"]
    df["mwh_per_customer"] = df["consumption_mwh"] / df["customers"]
    df["tco2e_per_customer"] = df["emissions_tco2e"] / df["customers"]
    return df


def checks() -> pd.DataFrame:
    """Compare my category sums with the totals DEWA prints in each booklet."""
    cons = pd.read_csv(ROOT / "data" / "consumption_by_category.csv")
    tot = pd.read_csv(ROOT / "data" / "totals_reported.csv").set_index("year")
    g = cons.groupby("year").agg(
        sum_categories_gwh=("consumption_gwh", "sum"), sum_customers=("customers", "sum")
    )
    g = g.join(tot[["total_energy_requirement_gwh", "total_customers"]])
    g["unallocated_gwh"] = g["total_energy_requirement_gwh"] - g["sum_categories_gwh"]
    g["unallocated_share"] = g["unallocated_gwh"] / g["total_energy_requirement_gwh"]
    g["customers_match"] = g["sum_customers"] == g["total_customers"]
    return g.reset_index()


if __name__ == "__main__":
    df = build()
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    cols = ["year", "category", "consumption_gwh", "customers", "ef_primary_tco2e_per_mwh",
            "emissions_tco2e", "ef_alternative_tco2e_per_mwh", "emissions_alt_tco2e",
            "mwh_per_customer", "tco2e_per_customer"]
    df[cols].to_csv(out / "inventory_by_category.csv", index=False)
    tot = df.groupby("year").agg(
        consumption_gwh=("consumption_gwh", "sum"), customers=("customers", "sum"),
        emissions_tco2e=("emissions_tco2e", "sum"), emissions_alt_tco2e=("emissions_alt_tco2e", "sum"),
    ).reset_index()
    tot.loc[tot["emissions_alt_tco2e"] == 0, "emissions_alt_tco2e"] = float("nan")
    tot["emissions_mtco2e"] = tot["emissions_tco2e"] / 1e6
    tot.to_csv(out / "inventory_total.csv", index=False)
    checks().to_csv(out / "source_checks.csv", index=False)
    print(df[cols].round(3).to_string(index=False))
    print(tot.round(3).to_string(index=False))
    print(checks().round(4).to_string(index=False))
