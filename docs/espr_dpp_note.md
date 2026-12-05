# ESPR, the Digital Product Passport and blade end-of-life: what this model can and cannot supply

Part 3 of the wind-blade-eol-lca project. This note connects the openLCA model (Part 1) and the sensitivity analyses (Part 2) to the EU product rules a blade manufacturer such as Nordex is preparing for.

## 1. Is a rotor blade covered, and when?

The ESPR (Regulation (EU) 2024/1781) applies in principle to all physical goods, including components and intermediate products. Obligations only start once a product-specific delegated act is adopted. Wind turbines and rotor blades are not among the priority product groups of the first working plan (COM(2025) 187, April 2025), so no blade-specific ecodesign requirements or DPP are expected before the plan's mid-term review in 2028. A turbine is affected indirectly through the intermediate products iron and steel (delegated act indicatively 2026) and aluminium (2027), which make up the tower, hub, nacelle frame and castings.

Landfill of blades is already restricted by other means. There is no EU-wide statutory landfill ban for composite blades. In Germany, the Landfill Ordinance (DepV) limits the total organic carbon of landfilled waste, and an epoxy-based composite exceeds that limit, so blades cannot be landfilled untreated. The Netherlands, Austria and Finland have comparable national restrictions, and the European wind industry, through WindEurope, committed in 2021 to reuse, recycle or recover all decommissioned blades and has applied a self-imposed landfill ban since 1 January 2026.

**Implication for this study:** the landfill scenario is a reference, not a realistic option for a blade in Germany. The decision that matters is between co-processing and mechanical recycling, and section 3 shows that this decision depends on the end-of-life allocation rule.

## 2. What a blade DPP would contain, and what this model supplies

Article 7 of the ESPR lets a delegated act require four kinds of information that matter for a blade. The table compares each with what this model produces.

| DPP information | This model | Reason |
|---|---|---|
| Carbon footprint | Partly | Covers the end-of-life stage per tonne of blade only. A product carbon footprint under ISO 14067 needs cradle-to-grave data per functional unit (for a turbine, per kWh). The results here could fill the end-of-life module of such a footprint. |
| Recycled content | Not at all | The model follows material leaving the blade, not recycled material entering it. |
| Recyclability | Partly | The model quantifies what each route achieves, but does not assess design features such as separability or material compatibility. IEA Wind Task 45 (Joustra et al. 2024) proposes a structured evaluation scheme rather than a single percentage. |
| Substances of concern | Not at all | The model tracks bulk fractions (glass, resin), not chemical substances. |

For substances of concern, a blade would need screening for at least: residual bisphenol A from BPA-based epoxy resins (bisphenol A has been on the REACH Candidate List since January 2017; ECHA 2018); PVC foam core material, which TNO (2026) identified as a contaminant in recycling trials with shredded blades; and the amine hardeners and coatings used in the resin system, which depend on the specific resin formulation.

The information a recycler needs most is the same information this model had to assume: fibre share, resin and core type, and where metals such as the lightning protection system sit. A blade DPP is most useful as a carrier of exactly these data along the value chain.

## 3. Which end-of-life rule, and why it decides the ranking

Cut-off and substitution are the two extremes of end-of-life accounting. The EF 3.1 method itself prescribes the Circular Footprint Formula (CFF, Commission Recommendation (EU) 2021/2279). Its default A = 0.5 halves both the burden and the credit of material recycling, while its default B = 0 keeps the full credit for energy recovery.

| Route (kg CO2e per tonne of blade) | Cut-off | CFF (A = 0.5, B = 0) | Substitution |
|---|---|---|---|
| Mechanical recycling, glass fibre credit | 51 | -263 | -532 |
| Cement co-processing | 815 | -212 | -273 |
| Mechanical recycling, filler credit | 51 | +17 | +29 |

Under substitution, mechanical recycling leads co-processing by 259 kg. Under the CFF the lead shrinks to 52 kg, because the formula halves the recycling credit but keeps the coal credit of co-processing in full. With a replacement ratio of 0.50 instead of 0.78, mechanical recycling comes out at -159 kg and co-processing becomes the better route. The break-even replacement ratio is 0.64.

The ranking between the two routes therefore depends on how much virgin fibre the recyclate really replaces. In CFF terms this is the quality ratio Q_sout/Q_p, and it is the single number a blade manufacturer would most need to measure.

Nordex's own LCA of the N175/6.X wind farm models NeoComp co-processing as thermal recovery only in its base case, with "partial material recycling in cement plant not considered" (Nordex 2026, section 3.3.3). An alternative case with substitution credits includes the partial material recycling (section 3.3.6 and section 4.4). This model's co-processing route credits both the coal and the mineral raw materials, so it corresponds to that alternative case, not to the base case.

## 4. What a manufacturer would have to measure

| Parameter (Part 2 range) | Largest swing in this model | Who holds the data |
|---|---|---|
| Glass fibre share (60 to 75 wt%) | 385 kg, co-processing cut-off | Manufacturer: blade bill of materials |
| Shredding energy (0.14 to 0.54 MJ/kg) | 67 kg, mechanical recycling | Recycler or pre-processor |
| Usable recyclate yield (40 to 70%) | 322 kg, recycling with glass fibre credit | Recycler |
| Replacement ratio (0.50 to 1.00) | 374 kg, recycling with glass fibre credit; decides recycling against co-processing under the CFF | User of the recyclate, market |
| Grid factor (605 to 113 g CO2e/kWh) | 37 kg; decides recycling (cut-off) against landfill only | Public projections |

The manufacturer controls only the parameter that matters least for the ranking. The two that decide it, yield and replacement ratio, sit with recyclers and the buyers of recyclate. Primary data from recycling partners would therefore improve this assessment more than any refinement of the blade model, and a DPP that carries composition data forward and quality data back would close that gap.

## References

- European Commission (2025). Ecodesign for Sustainable Products and Energy Labelling Working Plan 2025-2030. COM(2025) 187 final.
- Commission Recommendation (EU) 2021/2279 on the use of the Environmental Footprint methods.
- Joustra, J.J., Beauson, J. et al. (2024). Evaluating recyclability of wind turbine blades: suggestion for an evaluation scheme. IEA Wind TCP Task 45, Deliverable 2.3. doi:10.5281/zenodo.10941921
- Liu, P., Meng, F., Barlow, C.Y. (2019). Wind turbine blade end-of-life options: an eco-audit comparison. Journal of Cleaner Production 212, 1268-1281.
- Regulation (EU) 2024/1781 (Ecodesign for Sustainable Products Regulation).
- Verordnung über Deponien und Langzeitlager (Deponieverordnung, DepV), 2009.
- WindEurope (2021). Wind industry calls for Europe-wide ban on landfilling turbine blades. Press release, 16 June 2021.
- WindEurope (2025). Where do wind turbine blades go when they are decommissioned? 14 November 2025. (Self-imposed industry landfill ban effective 1 January 2026.)
- Nordex (2026). EPD of a Nordex wind farm with Delta4000 N175/6.X turbines: LCA Report, V1.0, 8 April 2026.
- ECHA (2018). Seven new substances added to the Candidate List, entry for bisphenol-A updated. ECHA/PR/18/01, 15 January 2018.
- TNO (2026). Scaling high-value recycling for wind turbine blades. 2 July 2026.
