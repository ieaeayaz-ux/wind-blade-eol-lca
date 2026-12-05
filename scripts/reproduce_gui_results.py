"""Step 1 of Part 2: recalculate the GUI product systems through olca-ipc.

Finds every product system whose name contains "blade", calculates it with
EF 3.1 (no allocation), prints climate change, and saves all impact
categories to results/gui_results_all_categories.csv.

Before running: openLCA open, ELCD database active,
Tools > Developer tools > IPC Server started on port 8080.
"""

import csv
from pathlib import Path

import olca_ipc as ipc
import olca_schema as o

OUT = Path(__file__).resolve().parent.parent / "results" / "gui_results_all_categories.csv"

client = ipc.Client(8080)

# 1. Find the impact method
methods = [m for m in client.get_descriptors(o.ImpactMethod)
           if "EF 3.1" in (m.name or "")]
if not methods:
    raise SystemExit("No EF 3.1 method found. Is the right database open?")
method = methods[0]
print(f"Method: {method.name}")

# 2. Find your product systems
systems = sorted([s for s in client.get_descriptors(o.ProductSystem)
                  if "blade" in (s.name or "").lower()],
                 key=lambda s: s.name)
if not systems:
    raise SystemExit("No product system with 'blade' in its name found.")
print(f"{len(systems)} product systems found\n")

# 3. Calculate each one
rows = []
for system in systems:
    setup = o.CalculationSetup(
        target=system,
        impact_method=method,
        allocation=o.AllocationType.NO_ALLOCATION,
    )
    result = client.calculate(setup)
    result.wait_until_ready()

    climate = None
    for value in result.get_total_impacts():
        cat = value.impact_category
        rows.append({"product_system": system.name,
                     "impact_category": cat.name,
                     "unit": cat.ref_unit or "",
                     "amount": value.amount})
        if cat.name == "Climate change":
            climate = value.amount
    result.dispose()

    shown = f"{climate:10.1f}" if climate is not None else "   not found"
    print(f"{shown} kg CO2e   {system.name}")

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["product_system", "impact_category", "unit", "amount"])
    w.writeheader()
    w.writerows(rows)
print(f"\nSaved {len(rows)} rows to {OUT}")
