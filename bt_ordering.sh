#!/bin/bash

OUTFILE="ordering_hw3.csv"

python3 - <<'PY'
import os
import csv

from parser_wrapper import load_csp_instance
from ac_solver import ACSolver
from bt_solver import BTSolver

# ---------------------------------------------------
# Heuristic mapping (Professor labels → solver flags)
# ---------------------------------------------------
heur_map = {
    "id-var-st": "LX",
    "ld-var-st": "LD",
    "deg-var-st": "DEG",
    "ddr-var-st": "DD"
}

# ---------------------------------------------------
# Collect ALL xml files safely
# ---------------------------------------------------
def looks_like_xcsp(filename):
    try:
        with open(filename, "r", encoding="utf-8", errors="ignore") as fh:
            txt = fh.read(5000)
        return ("<domains" in txt) and ("<variables" in txt)
    except:
        return False

xml_files = sorted([f for f in os.listdir(".") if f.endswith(".xml")])
xml_files = [f for f in xml_files if looks_like_xcsp(f)]

instances = []
all_orderings = []

# ---------------------------------------------------
# Process each XML file
# ---------------------------------------------------
for f in xml_files:

    try:
        problem = load_csp_instance(f)
    except:
        print(f"Skipping invalid XML: {f}")
        continue

    # Enforce Node Consistency (HW3 requirement)
    ac = ACSolver(problem)
    ac.enforce_nc()

    inst_label = getattr(problem, "name", os.path.splitext(f)[0])
    instances.append(inst_label)

    instance_orderings = []

    for label, heur in heur_map.items():

        bt = BTSolver(problem, heur, "static")

        # Sync domains after NC
        if hasattr(bt, "apply_nc_domains_from_acsolver"):
            bt.apply_nc_domains_from_acsolver(ac.current_domains)

        bt.set_static_variable_order()

        ord_list = [v.name for v in bt.current_path]
        instance_orderings.append(ord_list)

    all_orderings.append(instance_orderings)

if not instances:
    open("ordering_hw3.csv", "w").close()
    print("No valid instances found.")
    exit()

# ---------------------------------------------------
# Determine max ordering length
# ---------------------------------------------------
max_len = 0
for inst in all_orderings:
    for ord_list in inst:
        max_len = max(max_len, len(ord_list))

# ---------------------------------------------------
# Write CSV in Professor's exact layout
# ---------------------------------------------------
with open("ordering_hw3.csv", "w", newline="", encoding="utf-8") as out:
    w = csv.writer(out)

    # ---- Row 1: Instance names (each spans 4 columns) ----
    row1 = [""]
    for inst in instances:
        row1.extend([inst, "", "", ""])
    w.writerow(row1)

    # ---- Row 2: Sub-headers ----
    row2 = [""]
    for _ in instances:
        row2.extend(["id-var-st", "ld-var-st", "deg-var-st", "ddr-var-st"])
    w.writerow(row2)

    # ---- Ordering rows ----
    for i in range(max_len):
        row = [""]
        for inst in all_orderings:
            for ord_list in inst:
                row.append(ord_list[i] if i < len(ord_list) else "")
        w.writerow(row)

print("Ordering sheet written to ordering_hw3.csv")
PY
