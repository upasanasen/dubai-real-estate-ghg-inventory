"""Excel workbook with live formulas, so every figure can be audited by hand."""
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as L

ROOT = Path(__file__).resolve().parents[1]
cons = pd.read_csv(ROOT / "data" / "consumption_by_category.csv")
ef = pd.read_csv(ROOT / "data" / "grid_emission_factors.csv")
tot = pd.read_csv(ROOT / "data" / "totals_reported.csv")
years = sorted(cons.year.unique()); n = len(years)
F = "Arial"; HEAD = PatternFill("solid", fgColor="14211D"); INPUT = Font(name=F, color="0000FF")
wb = Workbook()


def head(ws, row, labels):
    for i, t in enumerate(labels, 1):
        c = ws.cell(row, i, t); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center")


def finish(ws, widths):
    for row in ws.iter_rows():
        for c in row:
            if c.font.name != F or (not c.font.b and c.font.color is None):
                c.font = Font(name=F, bold=c.font.b, color=c.font.color)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[L(i)].width = w


# --- About
ws = wb.active; ws.title = "About"
lines = ["Dubai real estate operational GHG inventory, 2017 to 2025",
         "Scope 2 emissions from electricity used by DEWA residential and commercial customers.",
         "Emissions (tCO2e) = consumption (GWh) x 1000 x grid emission factor (tCO2e/MWh) of the same year.",
         "Blue cells on the Inputs sheet are figures read from DEWA publications. Black cells are formulas.",
         "Inputs: consumption, customers and emission factors, each with its source.",
         "Inventory: emissions by category and year, per customer figures, 2021 under both factors.",
         "Decomposition: additive LMDI split of the 2017 to 2025 change into customers, use per customer and grid factor.",
         "Checks: my category sums against the totals DEWA prints.",
         "Author: Upasana Sen. Data: Dubai Electricity and Water Authority (DEWA)."]
for i, t in enumerate(lines, 1):
    ws.cell(i, 1, t).font = Font(name=F, bold=(i == 1), size=14 if i == 1 else 11)
ws.column_dimensions["A"].width = 120

# --- Inputs
wi = wb.create_sheet("Inputs")
head(wi, 1, ["Year", "Residential consumption (GWh)", "Commercial consumption (GWh)", "Residential customers",
             "Commercial customers", "Grid factor, primary (tCO2e/MWh)", "Grid factor, alternative (tCO2e/MWh)",
             "Consumption and customers source", "PDF page, consumption", "PDF page, customers",
             "Grid factor source", "Note"])
for r, y in enumerate(years, 2):
    g = cons[cons.year == y].set_index("category"); e = ef[ef.year == y].iloc[0]
    vals = [y, g.loc["Residential", "consumption_gwh"], g.loc["Commercial", "consumption_gwh"],
            g.loc["Residential", "customers"], g.loc["Commercial", "customers"], e.ef_primary_tco2e_per_mwh,
            None if pd.isna(e.ef_alternative_tco2e_per_mwh) else e.ef_alternative_tco2e_per_mwh,
            g.loc["Residential", "source_file"], g.loc["Residential", "pdf_page_consumption"],
            g.loc["Residential", "pdf_page_customers"],
            e.source_primary + ("" if pd.isna(e.source_alternative) else " | alternative: " + e.source_alternative),
            "" if pd.isna(e.note) else e.note]
    for cidx, v in enumerate(vals, 1):
        c = wi.cell(r, cidx, int(v) if cidx in (1, 2, 3, 4, 5, 9, 10) else v)
        if 2 <= cidx <= 7: c.font = INPUT
        if cidx in (2, 3, 4, 5): c.number_format = "#,##0"
        if cidx in (6, 7): c.number_format = "0.0000"
        if cidx == 1: c.number_format = "0"
finish(wi, [8, 16, 16, 14, 14, 16, 16, 34, 12, 12, 70, 50]); wi.row_dimensions[1].height = 48; wi.freeze_panes = "B2"

# --- Inventory
wv = wb.create_sheet("Inventory")
head(wv, 1, ["Year", "Residential emissions (tCO2e)", "Commercial emissions (tCO2e)", "Total emissions (tCO2e)",
             "Total (MtCO2e)", "Residential MWh per customer", "Commercial MWh per customer",
             "Residential tCO2e per customer", "Commercial tCO2e per customer",
             "Total with alternative factor (tCO2e)", "Difference, alternative minus primary (tCO2e)"])
for r in range(2, n + 2):
    wv.cell(r, 1, f"=Inputs!A{r}").number_format = "0"
    wv.cell(r, 2, f"=Inputs!B{r}*1000*Inputs!F{r}")
    wv.cell(r, 3, f"=Inputs!C{r}*1000*Inputs!F{r}")
    wv.cell(r, 4, f"=B{r}+C{r}")
    wv.cell(r, 5, f"=D{r}/1000000")
    wv.cell(r, 6, f"=Inputs!B{r}*1000/Inputs!D{r}")
    wv.cell(r, 7, f"=Inputs!C{r}*1000/Inputs!E{r}")
    wv.cell(r, 8, f"=B{r}/Inputs!D{r}")
    wv.cell(r, 9, f"=C{r}/Inputs!E{r}")
    wv.cell(r, 10, f'=IF(Inputs!G{r}="","",(Inputs!B{r}+Inputs!C{r})*1000*Inputs!G{r})')
    wv.cell(r, 11, f'=IF(J{r}="","",J{r}-D{r})')
    for c in (2, 3, 4, 10, 11): wv.cell(r, c).number_format = "#,##0"
    for c in (5, 6, 7, 8, 9): wv.cell(r, c).number_format = "0.00"
last = n + 1
wv.cell(last + 2, 1, "Change, first to last year"); wv.cell(last + 2, 4, f"=D{last}-D2").number_format = "#,##0"
wv.cell(last + 3, 1, "Change, percent"); wv.cell(last + 3, 4, f"=D{last}/D2-1").number_format = "0.0%"
finish(wv, [26, 16, 16, 16, 12, 14, 14, 14, 14, 18, 18]); wv.row_dimensions[1].height = 48; wv.freeze_panes = "B2"

# --- Decomposition
wd = wb.create_sheet("Decomposition")
wd.cell(1, 1, f"Additive LMDI decomposition, {years[0]} to {years[-1]}").font = Font(name=F, bold=True, size=12)
wd.cell(2, 1, "Identity per category: Emissions = customers x MWh per customer x grid factor. "
              "Effect = L x LN(end/start), where L = (E_end - E_start) / (LN(E_end) - LN(E_start)). Method: Ang (2005).")
head(wd, 4, ["Quantity", "Residential", "Commercial", "Total"])
rows = [("Emissions start (tCO2e)", "=Inventory!B2", "=Inventory!C2"),
        ("Emissions end (tCO2e)", f"=Inventory!B{last}", f"=Inventory!C{last}"),
        ("Change (tCO2e)", "=B6-B5", "=C6-C5"),
        ("Logarithmic mean L", "=(B6-B5)/(LN(B6)-LN(B5))", "=(C6-C5)/(LN(C6)-LN(C5))"),
        ("Customers effect (tCO2e)", f"=B8*LN(Inputs!D{last}/Inputs!D2)", f"=C8*LN(Inputs!E{last}/Inputs!E2)"),
        ("Use per customer effect (tCO2e)", f"=B8*LN(Inventory!F{last}/Inventory!F2)", f"=C8*LN(Inventory!G{last}/Inventory!G2)"),
        ("Grid factor effect (tCO2e)", f"=B8*LN(Inputs!F{last}/Inputs!F2)", f"=C8*LN(Inputs!F{last}/Inputs!F2)"),
        ("Demand effect = customers + use per customer (tCO2e)", "=B9+B10", "=C9+C10"),
        ("Residual, should be zero (tCO2e)", "=B7-B9-B10-B11", "=C7-C9-C10-C11")]
for r, (lab, fb, fc) in enumerate(rows, 5):
    wd.cell(r, 1, lab); wd.cell(r, 2, fb); wd.cell(r, 3, fc)
    wd.cell(r, 4, "" if r == 8 else f"=B{r}+C{r}")
    for c in (2, 3, 4): wd.cell(r, c).number_format = "#,##0"
wd.cell(15, 1, "Grid effect as share of demand effect"); wd.cell(15, 4, "=-D11/D12").number_format = "0.0%"
finish(wd, [52, 18, 18, 18])

# --- Checks
wc = wb.create_sheet("Checks")
head(wc, 1, ["Year", "Sum of all five categories (GWh)", "Total energy requirement, DEWA (GWh)",
             "Not allocated to a category (GWh)", "Share not allocated", "Sum of customers, four categories",
             "Total customers, DEWA", "Customers match"])
for r, y in enumerate(years, 2):
    g = cons[cons.year == y]; t = tot[tot.year == y].iloc[0]
    wc.cell(r, 1, int(y)).number_format = "0"
    wc.cell(r, 2, int(g.consumption_gwh.sum())).font = INPUT
    wc.cell(r, 3, int(t.total_energy_requirement_gwh)).font = INPUT
    wc.cell(r, 4, f"=C{r}-B{r}"); wc.cell(r, 5, f"=D{r}/C{r}").number_format = "0.0%"
    wc.cell(r, 6, int(g.customers.sum())).font = INPUT
    wc.cell(r, 7, int(t.total_customers)).font = INPUT
    wc.cell(r, 8, f'=IF(F{r}=G{r},"Yes","No")')
    for c in (2, 3, 4, 6, 7): wc.cell(r, c).number_format = "#,##0"
wc.cell(n + 3, 1, "The gap between the category sum and the total energy requirement is not explained in the booklets. "
                  "It is consistent with network losses, but DEWA does not label it there.")
finish(wc, [8, 18, 18, 18, 12, 18, 16, 12]); wc.row_dimensions[1].height = 48

wb.save(ROOT / "workbook" / "dubai_ghg_inventory.xlsx"); print("workbook written")
