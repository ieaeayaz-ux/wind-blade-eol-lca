"""Part 2, step 3: one-at-a-time sensitivity on four model assumptions.

How it works
1. Creates four global parameters in openLCA (gf_share, rec_yield, gf_ratio, shred_mj).
2. Copies each of your blade processes into the folder
   "Blade EoL parameter sensitivity" and replaces fixed amounts with formulas,
   e.g. "landfill of plastic" -300 becomes  -300 * (1 - gf_share) / 0.3.
   At the base values every formula gives back your original amount.
3. Calculates every route 9 times: base, then each parameter at low and high
   while the other three stay at base (one at a time).
4. Saves results/parameter_sensitivity.csv and results/fig_tornado.png.

Your GUI processes are not changed. Rerunning replaces the script's own copies.
Check the printed "formula map": every exchange should have the formula you expect.
"""

import copy
import csv
import uuid
from pathlib import Path

import matplotlib.pyplot as plt
import olca_ipc as ipc
import olca_schema as o

ROOT = Path(__file__).resolve().parent.parent
CATEGORY = "Blade EoL parameter sensitivity"
NAMESPACE = uuid.UUID("8c2d4e71-5b3a-4f19-a6e2-1d7c9b0f4a28")

# name: (low, base, high, label for the chart)
PARAMS = {
    "gf_share":  (0.60, 0.70, 0.75, "Glass fibre share (60 / 70 / 75 wt%)"),
    "rec_yield": (0.40, 0.55, 0.70, "Usable recyclate yield (40 / 55 / 70 %)"),
    "gf_ratio":  (0.50, 0.78, 1.00, "Glass fibre replacement ratio (0.50 / 0.78 / 1.00)"),
    "shred_mj":  (0.14, 0.27, 0.54, "Shredding energy (0.14 / 0.27 / 0.54 MJ/kg)"),
}
BASE = {k: v[1] for k, v in PARAMS.items()}

# What each scaling type means, written as a ratio that equals 1 at the base values
SCALE = {
    "resin":    "(1 - gf_share) / 0.3",          # anything driven by epoxy mass
    "glass":    "gf_share / 0.7",                # anything driven by glass mass
    "yield":    "rec_yield / 0.55",              # recyclate sold as filler
    "rejects":  "(1 - rec_yield) / 0.45",        # recycling rejects to landfill
    "fibre":    "(rec_yield * gf_ratio) / (0.55 * 0.78)",  # glass fibre credit
    "shred":    "shred_mj / 0.27",               # shredding electricity
}


def fixed_id(text):
    return str(uuid.uuid5(NAMESPACE, text))


def scaling_type(process_name, ex):
    """Decide which assumption drives this exchange. None = keep it fixed."""
    if ex.is_quantitative_reference:
        return None
    provider = ex.default_provider.name if ex.default_provider else ""
    text = f"{ex.flow.name} | {provider}".lower()
    recycling = "recycling" in process_name.lower()

    if "landfill of plastic" in text or "incineration of plastic" in text:
        return "resin"
    if "landfill of glass" in text:
        return "rejects" if recycling else "glass"
    if "incineration of glass" in text:
        return "glass"
    if "electricity" in text:
        return "shred"
    if "carbon dioxide, fossil" in text:
        # +770 (resin burned) and -851 (coal avoided) follow the resin,
        # -121 (limestone calcination avoided) follows the glass
        return "resin" if abs(ex.amount) > 300 else "glass"
    if "hard coal" in text:
        return "resin"
    if "sand" in text:
        return "glass"
    if "glass fibre" in text:
        return "fibre"
    if "calcium carbonate" in text:
        return "yield"
    return "UNMATCHED"


client = ipc.Client(8080)

# 1. Global parameters
for name, (low, base, high, _) in PARAMS.items():
    p = o.new_parameter(name, base)
    p.id = fixed_id(f"param-{name}")
    p.description = f"Sensitivity parameter; low {low}, base {base}, high {high}"
    client.put(p)
print("Global parameters set:", ", ".join(PARAMS))

# 2. Original processes
originals = []
for d in client.get_descriptors(o.Process):
    name = d.name or ""
    cat = d.category or ""
    if ("blade" in name.lower() and not name.startswith("[")
            and "sensitivity" not in cat.lower()):
        originals.append(client.get(o.Process, d.id))
originals.sort(key=lambda p: p.name)
print(f"{len(originals)} original blade processes found\n")

# 3. Parametric copies + product systems
method = next(m for m in client.get_descriptors(o.ImpactMethod) if "EF 3.1" in (m.name or ""))
linking = o.LinkingConfig(prefer_unit_processes=False,
                          provider_linking=o.ProviderLinking.ONLY_DEFAULTS)
existing = {s.name: s for s in client.get_descriptors(o.ProductSystem)}
systems = {}
unmatched = 0

print("FORMULA MAP (check this)")
for p in originals:
    v = copy.deepcopy(p)
    v.id = fixed_id(p.id)
    v.name = f"[param] {p.name}"
    v.category = CATEGORY
    v.version, v.last_change = None, None
    print(f"\n  {p.name}")
    for ex in v.exchanges:
        kind = scaling_type(p.name, ex)
        if kind is None:
            continue
        if kind == "UNMATCHED":
            unmatched += 1
            print(f"    !! kept fixed: {ex.flow.name} ({ex.amount})")
            continue
        ex.amount_formula = f"{ex.amount} * {SCALE[kind]}"
        print(f"    {ex.flow.name[:45]:<45} {ex.amount:>9.1f}  -> {kind}")
    client.put(v)
    if v.name in existing:
        client.delete(existing[v.name])
    ps = client.create_product_system(v, linking)
    systems[p.name] = o.Ref(ref_type=o.RefType.ProductSystem, id=ps.id)

if unmatched:
    print(f"\n{unmatched} exchanges were not matched and stay fixed. Tell Claude before using the results.")


# 4. Calculate base + each parameter low/high
def climate(system_ref, values):
    redefs = [o.ParameterRedef(name=k, value=val) for k, val in values.items()]
    setup = o.CalculationSetup(target=system_ref, impact_method=method,
                               allocation=o.AllocationType.NO_ALLOCATION,
                               parameters=redefs)
    r = client.calculate(setup)
    r.wait_until_ready()
    val = next(x.amount for x in r.get_total_impacts()
               if x.impact_category.name == "Climate change")
    r.dispose()
    return val


rows = []
for route, ref in systems.items():
    base_val = climate(ref, BASE)
    rows.append({"route": route, "parameter": "base", "setting": "base",
                 "value": "", "climate_kg_co2e": round(base_val, 1)})
    for name, (low, base, high, _) in PARAMS.items():
        for setting, value in (("low", low), ("high", high)):
            vals = dict(BASE, **{name: value})
            rows.append({"route": route, "parameter": name, "setting": setting,
                         "value": value, "climate_kg_co2e": round(climate(ref, vals), 1)})

out_csv = ROOT / "results" / "parameter_sensitivity.csv"
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)


# 5. Print table and draw tornado charts (change from base, one panel per route)
def short(route):
    return route.replace("Blade end-of-life, ", "").replace("Blade end of life ", "")


print(f"\n{'Route':<48}{'base':>8}" + "".join(f"{k + ' lo':>13}{k + ' hi':>13}" for k in PARAMS))
for route in systems:
    r = {(x["parameter"], x["setting"]): x["climate_kg_co2e"] for x in rows if x["route"] == route}
    line = f"{short(route):<48}{r[('base', 'base')]:>8.1f}"
    for k in PARAMS:
        line += f"{r[(k, 'low')]:>13.1f}{r[(k, 'high')]:>13.1f}"
    print(line)

routes = list(systems)
fig, axes = plt.subplots(len(routes), 1, figsize=(8, 1.6 * len(routes)), sharex=True)
labels = [PARAMS[k][3] for k in PARAMS]
for ax, route in zip(axes, routes):
    r = {(x["parameter"], x["setting"]): x["climate_kg_co2e"] for x in rows if x["route"] == route}
    base_val = r[("base", "base")]
    y = range(len(PARAMS))
    lows = [r[(k, "low")] - base_val for k in PARAMS]
    highs = [r[(k, "high")] - base_val for k in PARAMS]
    ax.barh(y, lows, height=0.35, align="edge", color="#9ecae1", label="low value")
    ax.barh(y, highs, height=-0.35, align="edge", color="#2171b5", label="high value")
    ax.axvline(0, color="#555555", linewidth=0.8)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=7)
    ax.set_title(f"{short(route)}   (base {base_val:.0f} kg CO2e/t)", fontsize=9, loc="left")
    ax.grid(axis="x", color="#e5e5e5", linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
axes[0].legend(fontsize=7, loc="lower right", frameon=False)
axes[-1].set_xlabel("Change in climate change result from base (kg CO2e per tonne of blade)")
fig.tight_layout()
out_fig = ROOT / "results" / "fig_tornado.png"
fig.savefig(out_fig, dpi=200)
print(f"\nSaved {out_csv.name} and {out_fig.name} in results/")
