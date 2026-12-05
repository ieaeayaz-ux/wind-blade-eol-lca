# Manual openLCA results: blade end-of-life (Part 1)

Software: openLCA 2.7.1, ELCD 3.2 (GreenDelta v2_18), openLCA LCIA Methods 2.8.0, EF 3.1 (adapted).
Functional unit: treatment of 1 tonne of end-of-life wind turbine blade (GFRP, 70 wt% glass fibre, 30 wt% epoxy).
Allocation: none. Providers linked explicitly ("Only link default providers").

## Climate change (kg CO2e per tonne of blade)

| Route | Cut-off | Substitution |
|---|---|---|
| Landfill | 30 | not applicable |
| Cement co-processing | 815 | -273 |
| Mechanical recycling | 51 | -532 (replaces glass fibre) / +29 (replaces filler) |
| Incineration (ELCD datasets) | not applicable | 349 (energy credits built into the datasets) |

## Breakdown

- Landfill: landfill of plastic waste (300 kg) and of glass/inert waste (700 kg): 30.2.
- Incineration: plastics 312.1 + glass/inert 37.1 = 349.2.
- Co-processing, cut-off: resin combustion 770 + electricity for shredding 45 = 815.
- Co-processing, substitution: direct CO2 -202 (770 emitted, minus 851 from avoided coal combustion and 121 from avoided limestone calcination), electricity 45, avoided hard coal supply -115, avoided sand about -1. Total -273.
- Mechanical recycling, cut-off: electricity 45.4 + landfill of 450 kg rejects 5.6 = 51.0.
- Mechanical recycling, substitution: same plus a credit of -582.9 for 429 kg avoided glass fibre (total -532), or -22.0 for 550 kg avoided calcium carbonate filler (total +29).

## Assumptions

- Composition 70% glass fibre, 30% epoxy (upper end of Liu, Meng and Barlow 2019).
- Epoxy: 30 MJ/kg, 70 wt% carbon, so 770 kg fossil CO2 per tonne of blade when burned.
- Hard coal: 25.8 MJ/kg, 94.6 kg CO2/GJ (IPCC 2006), so 349 kg coal replaced.
- Glass fibre: 22% CaO (121 kg avoided calcination CO2) and 54% SiO2 (378 kg sand replaced).
- Shredding: 0.27 MJ/kg (270 MJ/t), German grid mix from ELCD.
- Mechanical recycling: 55% usable recyclate; 450 kg rejects to landfill.

## Findings

1. The choice of method reverses the ranking. Co-processing goes from the worst route (815, cut-off) to a net benefit (-273, substitution), a swing of about 1,090 kg.
2. For recycling, the material assumed to be replaced matters most. Replacing virgin glass fibre versus a filler shifts the result by about 560 kg.
3. The ELCD incineration datasets already contain energy credits, so they cannot be compared directly with the cut-off results.
4. Limitations: the ELCD German grid is old (about 0.6 kg CO2e/kWh), no transport is included yet, and the free databases have no cement kiln or clay data, so the calcination credit was calculated by hand.
