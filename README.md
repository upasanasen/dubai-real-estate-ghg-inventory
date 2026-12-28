# FOURIER — Facility Operations, Utilities, Real-estate Inventory & Emissions Report

## Question

What are the operational electricity emissions of Dubai's residential and commercial building stock by year? How much of the change over time comes from demand growth, and how much from a cleaner grid?

I built this as a sector-level Scope 2 inventory. It follows the same accounting logic as my forest fire emissions project: activity data, multiplied by an emission factor, summed into an inventory.

## Short answer

| | 2017 | 2025 | Change |
|---|---|---|---|
| Electricity used, residential and commercial (GWh) | 33,613 | 49,302 | +46.7% |
| Customer accounts, residential and commercial | 786,487 | 1,248,307 | +58.7% |
| DEWA grid emission factor (tCO2e/MWh) | 0.4333 | 0.3833 | -11.5% |
| Emissions (MtCO2e) | 14.56 | 18.90 | +29.8% |

Emissions rose by 4.33 MtCO2e. The decomposition splits that change like this:

| Effect | MtCO2e |
|---|---|
| More customers | +5.82 |
| More electricity per customer | +0.55 |
| Cleaner grid | -2.04 |
| Net change | +4.33 |

Demand growth added 6.37 MtCO2e. The cleaner grid took back 2.04 MtCO2e, which is 32% of the demand effect. Dubai's grid got cleaner, but the building stock grew faster.

![Emissions by category](results/figures/01_emissions_by_category.png)
![Decomposition](results/figures/03_decomposition_2017_2025.png)

Two more findings:

- Commercial customers are about 20% of accounts but 61% of these emissions in 2025.
- The two categories moved in opposite directions per customer. Residential use per account fell 10.9%, from 21.5 to 19.2 MWh. Commercial use per account rose 13.5%, from 108.1 to 122.7 MWh.

![Use per customer](results/figures/04_use_per_customer_index.png)

## Data

All inputs come from the Dubai Electricity and Water Authority (DEWA). I read every figure from the source document myself. `data/SOURCES.md` lists each file, link, page and licence note.

| Input | Source | How I read it |
|---|---|---|
| Electricity consumption by customer category, GWh | DEWA Annual Statistics booklets, 2017 to 2025 | From the chart labels on the PDF page. Page numbers are in the data file. |
| Number of customers by category | Same booklets | Same |
| Grid emission factor, 2017 to 2019 | DEWA Sustainability Report 2021 | Table and chart |
| Grid emission factor, 2020 to 2024 | DEWA Integrated Report 2024, p. 153 | Chart |
| Grid emission factor, 2025 | DEWA web page on emissions and climate mitigation | Page text |

Checks I ran on the inputs (`results/source_checks.csv`):

- My four customer categories add up to DEWA's printed customer total in all nine years.
- My five consumption categories add up to 97% to 98% of DEWA's "total energy requirement". The booklets do not label the rest. It is consistent with network losses.

## Method

1. Emissions (tCO2e) = consumption (MWh) x grid emission factor (tCO2e/MWh). I use the factor DEWA published for the same year. I never carry one year's factor across the series.
2. I normalise by customer account to separate growth in the stock from change in intensity.
3. I split the 2017 to 2025 change with the additive LMDI method (Ang, 2005). For each category, emissions = customers x MWh per customer x grid factor. The three effects add up to the total change with no residual.

Accounting choices:

- **Standard.** Scope 2, location-based, as defined in the GHG Protocol Scope 2 Guidance. The IPCC 2006 Guidelines cover national inventories by source. They do not define Scope 2, so I do not claim them here.
- **Gases.** DEWA publishes its factor in CO2-equivalent only. I cannot split it into CO2, CH4 and N2O, so I report CO2e only. I did not find a statement of which global warming potentials DEWA uses, so I do not state one.
- **Which factor.** DEWA publishes two series: electricity only, and electricity and water combined. I use the electricity series. The combined one is higher and would overstate Scope 2.

### The 2021 factor conflict

DEWA has published two different electricity factors for 2021.

| Source | 2021 factor (tCO2e/MWh) | 2021 emissions (MtCO2e) |
|---|---|---|
| Sustainability Report 2021, p. 88 | 0.4010 | 15.66 |
| Integrated Report 2024, p. 153, and DEWA web page | 0.4293 | 16.77 |

DEWA does not explain the change. I use the later figure as my main series, because DEWA still publishes it. I run both. The gap is 1.11 MtCO2e for that one year. It does not affect the 2017 to 2025 decomposition, because 2021 is not an end point.

![Grid factor](results/figures/02_grid_emission_factor.png)

## Results

- `results/inventory_by_category.csv`: emissions, use per customer and emissions per customer, by category and year.
- `results/inventory_total.csv`: both categories together.
- `results/decomposition_full_period.csv`: 2017 to 2025.
- `results/decomposition_annual.csv`: year by year.
- `results/decomposition_annual_alt_2021_factor.csv`: year by year with the first-published 2021 factor.
- `workbook/dubai_ghg_inventory.xlsx`: the same accounting with live Excel formulas, so it can be audited by hand.

| Year | Residential (MtCO2e) | Commercial (MtCO2e) | Total (MtCO2e) |
|---|---|---|---|
| 2017 | 5.54 | 9.02 | 14.56 |
| 2018 | 5.55 | 9.08 | 14.63 |
| 2019 | 5.49 | 9.28 | 14.78 |
| 2020 | 5.65 | 8.55 | 14.20 |
| 2021 | 6.38 | 10.39 | 16.77 |
| 2022 | 6.33 | 10.36 | 16.70 |
| 2023 | 6.65 | 10.89 | 17.54 |
| 2024 | 7.25 | 11.67 | 18.91 |
| 2025 | 7.38 | 11.52 | 18.90 |

## Assumptions

| Assumption | Reason |
|---|---|
| Residential and commercial customers stand for the building stock | No open building-level consumption data exists for Dubai. These are the two DEWA categories that are mostly buildings. |
| The grid factor applies to metered consumption | DEWA reports intensity per MWh. I add nothing for network losses, so the result is slightly low. |
| 2021 uses the restated factor | It is the figure DEWA publishes now. The other value is shown next to it. |
| A customer is one DEWA account | DEWA counts accounts, not buildings or people. |

## Limits

- **Sector level only.** This cannot assess a single building, developer or district.
- **"Commercial" is not defined.** The booklets define only "Others" (mosques, police stations, government hospitals and schools, DEWA premises). The commercial category may include activity that is not real estate.
- **District cooling.** I could not find which category the electricity of district cooling plants falls in. If it sits in commercial or industrial, the residential cooling load is understated.
- **Government buildings are left out.** They sit in "Others", which I exclude.
- **Operational electricity only.** Embodied carbon, refrigerant leakage, fuel burned on site and water are out of scope. I left water out because I did not find a sourced emission factor for it.
- **Preliminary data.** DEWA marks its 2024 factor as preliminary in the Integrated Report 2024.
- **Use per customer is an average over accounts.** A fall in residential use per account can come from smaller homes, more efficient homes, or more accounts per building. This data cannot tell these apart.
- **Dubai only.** I did not find an equivalent open series for Abu Dhabi, so this does not cover the UAE.

One figure I could not confirm: a factor of 0.438 tCO2e/MWh is sometimes quoted for a 2018 inventory of The Sustainable City. DEWA's own 2018 figure is 0.4258.

## How to reproduce

```
pip install -r requirements.txt
python scripts/01_inventory.py
python scripts/02_decomposition.py
python scripts/03_charts.py
python scripts/04_build_workbook.py
```

The scripts read only the three CSV files in `data/`. To check an input, open the DEWA document named in the file and go to the page given.

## References

- Dubai Electricity and Water Authority. Annual Statistics booklets, 2017 to 2025. https://www.dewa.gov.ae/en/about-us/about-dewa/annual-statistics
- Dubai Electricity and Water Authority. Sustainability Report 2021.
- Dubai Electricity and Water Authority PJSC. Integrated Report 2024. https://feeds.dfm.ae/documents/2025/Mar/11/234e2cf3-a69a-47f0-820e-8a710606a59c/DEWA%20Integrated%20Repo.pdf
- Dubai Electricity and Water Authority. Emissions and climate mitigation efforts. https://dewa.gov.ae/en/about-us/sustainability/climate-change/emissions-mitigation-efforts
- World Resources Institute and WBCSD. GHG Protocol Scope 2 Guidance, 2015.
- Ang, B.W. (2005). The LMDI approach to decomposition analysis: a practical guide. Energy Policy, 33(7), 867-871. https://doi.org/10.1016/j.enpol.2003.10.010

## Author

Upasana Sen. Code under the MIT licence. The data belongs to DEWA and is reproduced here as individual figures with attribution.
