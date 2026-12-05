# Wind turbine blade end-of-life: an openLCA comparison with sensitivity analysis

Which end-of-life route has the lowest climate impact for a glass-fibre wind turbine blade, and how robust is that answer? This project models four routes in openLCA, automates the calculation and the sensitivity analyses through the openLCA Python interface (olca-ipc), and connects the results to the EU Ecodesign for Sustainable Products Regulation (ESPR) and the Digital Product Passport.

## Key result

Under the Circular Footprint Formula that the EF 3.1 method prescribes, mechanical recycling only beats cement co-processing if the recycled glass fibre replaces at least 64% of its mass in virgin fibre. The ranking of the two main routes depends on recyclate quality, not on the electricity grid.

## Scope

- **Functional unit:** treatment of 1 tonne of end-of-life rotor blade (GFRP, 70 wt% glass fibre, 30 wt% epoxy).
- **Routes:** landfill, incineration, cement co-processing, mechanical recycling (recyclate replacing virgin glass fibre or a mineral filler).
- **End-of-life accounting:** cut-off, substitution, and the Circular Footprint Formula (A = 0.5, B = 0).
- **Software and data:** openLCA 2.7.1, ELCD 3.2, EF 3.1 (openLCA LCIA methods 2.8.0), olca-ipc 2.7.0. No allocation.
- **Impact category reported:** climate change (all EF 3.1 categories are saved for the base case).

Blade lifetime does not change results per tonne of waste. It would matter only for a functional unit per kWh generated; the per-tonne results can be converted with blade mass and lifetime energy yield.

## Results (kg CO2e per tonne of blade)

| Route | Cut-off | CFF (A = 0.5, B = 0) | Substitution |
|---|---|---|---|
| Landfill | 30 | 30 | 30 |
| Incineration (ELCD datasets, energy credits built in) | n/a | 349 | 349 |
| Cement co-processing | 815 | -212 | -273 |
| Mechanical recycling, glass fibre credit | 51 | -263 | -532 |
| Mechanical recycling, filler credit | 51 | +17 | +29 |

Landfill gives the same value under every rule, because nothing is recovered and nothing is credited. For incineration, the ELCD datasets already contain the energy credits and cannot be split, so no cut-off value can be given; under the CFF with B = 0 energy recovery keeps its full credit, so the CFF value equals the substitution value.

The choice of accounting rule changes the result for co-processing by about 1,090 kg and decides whether it is the worst or the best route but one. Breakdowns and assumptions: [`results/manual_results.md`](results/manual_results.md).

## Sensitivity analysis

**Electricity grid.** The shredding step uses 75 kWh per tonne. Replacing the ELCD German grid (about 605 g CO2e/kWh) with the 2024 mix (343 g, IINAS 2025) or a 2030 projection (113 g, IINAS 2025) shifts the recycling results by up to 37 kg. This does not change the position of co-processing, but it decides mechanical recycling (cut-off) against landfill: the break-even grid factor is 329 g CO2e/kWh, so the two routes are practically equal today and recycling becomes clearly lower by 2030. The proxy grids carry fossil CO2 only, so this sensitivity is reported for climate change only.

**Model assumptions (one at a time).** Four assumptions were varied through openLCA global parameters and exchange formulas:

| Parameter | Low | Base | High | Basis |
|---|---|---|---|---|
| Glass fibre share | 60 wt% | 70 wt% | 75 wt% | Liu et al. (2019): up to 70 wt% in blades; 60 wt% as a resin-rich lower bound |
| Usable recyclate yield | 40% | 55% | 70% | Explicit assumption, plus or minus 15 points |
| Glass fibre replacement ratio | 0.50 | 0.78 | 1.00 | Base: 78% strength retention (Liu et al. 2019) |
| Shredding energy | 0.14 MJ/kg | 0.27 MJ/kg | 0.54 MJ/kg | Base from Liu et al. (2019); range half to double, assumption |

![Tornado chart](results/fig_tornado.png)

Recycling with a glass fibre credit stays the lowest route and co-processing (cut-off) the highest under every setting. Each route is driven by a different assumption: the replacement ratio and yield for recycling, the glass fibre share for co-processing and incineration, the shredding energy for recycling with cut-off. Recycling (cut-off) against landfill cannot be decided with the available data.

## ESPR and the Digital Product Passport

[`docs/espr_dpp_note.md`](docs/espr_dpp_note.md) asks what the ESPR and a blade DPP would require, and what this model can supply. Main points: rotor blades are not in the first ESPR working plan; landfill is already restricted nationally; under the Circular Footprint Formula the replacement ratio decides the ranking; and the two parameters that matter most (yield and replacement ratio) are held by recyclers and buyers of recyclate, not by the blade manufacturer.

## Limitations

- ELCD 3.2 is an old, free database. The German grid mix and the landfill and incineration datasets do not reflect current technology.
- The ELCD incineration datasets include energy credits, so incineration is not comparable with the cut-off results.
- Free databases contain no cement kiln data. The avoided limestone calcination CO2 (121 kg) was calculated by hand from the CaO content of the glass.
- Transport to the treatment site is not included.
- In the recycling routes the recyclate amount depends only on the yield, not on the fibre share of the blade.
- The 2024 and 2030 grid proxies contain fossil CO2 only.

## Repository

```
model/      openLCA processes exported as JSON-LD (import into an ELCD 3.2 database)
scripts/
  scan_database.py            lists candidate ELCD processes for each route
  reproduce_gui_results.py    recalculates the GUI product systems through olca-ipc
  grid_sensitivity.py         grid factor sensitivity (ELCD, 2024, 2030)
  parameter_sensitivity.py    global parameters, one-at-a-time sensitivity, tornado chart
results/    result tables (CSV, Markdown) and figures
docs/       ESPR and Digital Product Passport note
```

To rerun: open the ELCD 3.2 database in openLCA 2.7, import `model/blade_eol_processes.zip`, start the IPC server (Tools > Developer tools > IPC Server, port 8080), then run the scripts with Python 3 and `pip install olca-ipc matplotlib`.

## References

- Commission Recommendation (EU) 2021/2279 on the use of the Environmental Footprint methods.
- IINAS (2025). Short study for HEA on the primary energy use and greenhouse gas emissions of the German electricity mix (2024 value and projections to 2030 and 2050). Reported in pv magazine, 23 October 2025.
- IPCC (2006). Guidelines for National Greenhouse Gas Inventories, Volume 2, Chapter 1.
- Joustra, J.J., Beauson, J. et al. (2024). Evaluating recyclability of wind turbine blades. IEA Wind TCP Task 45, Deliverable 2.3. doi:10.5281/zenodo.10941921
- Liu, P., Meng, F., Barlow, C.Y. (2019). Wind turbine blade end-of-life options: an eco-audit comparison. Journal of Cleaner Production 212, 1268-1281.
- Regulation (EU) 2024/1781 (Ecodesign for Sustainable Products Regulation).
