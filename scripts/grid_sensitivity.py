"""Part 2, step 2: grid-factor sensitivity (climate change only).

For each of your blade end-of-life processes, the script makes three copies
in a separate folder, "Blade EoL grid sensitivity", and links the electricity
input to a different grid:

  ELCD   the original ELCD German grid mix (about 600 g CO2e/kWh)
  2024   proxy, 343 g CO2e/kWh (IINAS 2025, consumer-side, life cycle)
  2030   proxy, 113 g CO2e/kWh (IINAS 2025, NECP update scenario)

The two proxies emit fossil CO2 only, so ONLY the climate change result is
valid for them. That is why the script reports climate change only.

Your own GUI processes and product systems are not changed. Running the
script again replaces its own copies instead of adding new ones.

Output: results/grid_sensitivity.csv and a table in the terminal.
"""

import copy
import csv
import uuid
from pathlib import Path

import olca_ipc as ipc
import olca_schema as o

SENS_CATEGORY = "Blade EoL grid sensitivity"
NAMESPACE = uuid.UUID("3b1f6a52-9c1e-4f43-8d0e-6b2a7e5c9d11")
GRIDS = {  # label: kg CO2e per kWh (None = keep the ELCD provider)
    "ELCD": None,
    "2024": 0.343,
    "2030": 0.113,
}
OUT = Path(__file__).resolve().parent.parent / "results" / "grid_sensitivity.csv"


def fixed_id(text):
    """Same text gives the same ID, so a rerun overwrites instead of duplicating."""
    return str(uuid.uuid5(NAMESPACE, text))


client = ipc.Client(8080)

# 1. Your original blade processes (not the script's own copies)
originals = []
for d in client.get_descriptors(o.Process):
    name = d.name or ""
    if ("blade" in name.lower() and not name.startswith("[")
            and SENS_CATEGORY not in (d.category or "")):
        originals.append(client.get(o.Process, d.id))
originals.sort(key=lambda p: p.name)
print(f"{len(originals)} original blade processes found")

# 2. Take the electricity flow and the fossil CO2 flow from your own processes
elec_flow, co2_flow = None, None
for p in originals:
    for ex in p.exchanges:
        fname = (ex.flow.name or "").lower()
        if ex.is_input and fname == "electricity" and elec_flow is None:
            elec_flow = ex.flow
            elec_unit = ex.unit.name if ex.unit else "?"
        if (not ex.is_input) and fname.startswith("carbon dioxide, fossil") and co2_flow is None:
            co2_flow = ex.flow
if elec_flow is None or co2_flow is None:
    raise SystemExit("Could not find the electricity or fossil CO2 flow in your processes.")
print(f"Electricity flow unit: {elec_unit}   (the proxies assume MJ)")
if elec_unit != "MJ":
    raise SystemExit("Electricity is not in MJ. Stop and tell Claude.")

# 3. Build the two grid proxy processes (1 MJ electricity out, fossil CO2 out)
providers = {}
for label, kg_per_kwh in GRIDS.items():
    if kg_per_kwh is None:
        continue
    proxy = o.new_process(f"Electricity, DE grid {label} proxy "
                          f"({kg_per_kwh * 1000:.0f} g CO2e/kWh, climate only)")
    proxy.id = fixed_id(f"proxy-{label}")
    proxy.category = SENS_CATEGORY
    proxy.process_type = o.ProcessType.UNIT_PROCESS
    ref = o.new_output(proxy, elec_flow, 1.0)
    ref.is_quantitative_reference = True
    o.new_output(proxy, co2_flow, kg_per_kwh / 3.6)  # kg CO2 per MJ
    client.put(proxy)
    providers[label] = o.Ref(ref_type=o.RefType.Process, id=proxy.id, name=proxy.name)

# 4. Impact method and the climate change category
method = next(m for m in client.get_descriptors(o.ImpactMethod) if "EF 3.1" in (m.name or ""))
linking = o.LinkingConfig(prefer_unit_processes=False,
                          provider_linking=o.ProviderLinking.ONLY_DEFAULTS)
existing_systems = {s.name: s for s in client.get_descriptors(o.ProductSystem)}

# 5. Copy each process per grid, relink electricity, calculate
rows = []
for p in originals:
    uses_electricity = any(ex.is_input and ex.flow.id == elec_flow.id for ex in p.exchanges)
    for label in GRIDS:
        variant = copy.deepcopy(p)
        variant.id = fixed_id(f"{p.id}-{label}")
        variant.name = f"[grid {label}] {p.name}"
        variant.category = SENS_CATEGORY
        variant.version, variant.last_change = None, None
        if label in providers:
            for ex in variant.exchanges:
                if ex.is_input and ex.flow.id == elec_flow.id:
                    ex.default_provider = providers[label]
        client.put(variant)

        if variant.name in existing_systems:          # replace an old copy
            client.delete(existing_systems[variant.name])
        system = client.create_product_system(variant, linking)
        system_ref = o.Ref(ref_type=o.RefType.ProductSystem, id=system.id)

        setup = o.CalculationSetup(target=system_ref, impact_method=method,
                                   allocation=o.AllocationType.NO_ALLOCATION)
        result = client.calculate(setup)
        result.wait_until_ready()
        climate = next(v.amount for v in result.get_total_impacts()
                       if v.impact_category.name == "Climate change")
        result.dispose()

        rows.append({"route": p.name, "grid": label,
                     "uses_electricity": uses_electricity,
                     "climate_change_kg_co2e": round(climate, 2)})

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

# 6. Table: one row per route, one column per grid
print(f"\n{'Route':<70}" + "".join(f"{g:>10}" for g in GRIDS))
for p in originals:
    values = {r["grid"]: r["climate_change_kg_co2e"] for r in rows if r["route"] == p.name}
    short = p.name.replace("Blade end-of-life, ", "").replace("Blade end of life ", "")
    print(f"{short:<70}" + "".join(f"{values[g]:>10.1f}" for g in GRIDS))
print(f"\nSaved to {OUT}")
