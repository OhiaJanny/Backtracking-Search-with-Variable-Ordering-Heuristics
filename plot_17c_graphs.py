import pandas as pd
import matplotlib.pyplot as plt

# Read CSV: skip the first row (group headers)
df = pd.read_csv("Graph_17c.csv", skiprows=1)

# Clean column names (important!)
df.columns = df.columns.str.strip()

# Sanity check (optional but helpful)
print("Columns detected:")
print(df.columns.tolist())

# -----------------------------
# FIGURE 1: NC + AC1 Metrics vs Tightness
# -----------------------------
plt.figure(figsize=(8, 5))

plt.plot(df["t"], df["fval"], label="fval", linewidth=2)
plt.plot(df["t"], df["iSize"], label="iSize", linewidth=2)
plt.plot(df["t"], df["fSize"], label="fSize", linewidth=2)
plt.plot(df["t"], df["fEffect"], label="fEffect", linewidth=2)

plt.title("NC + AC1 Average As Tightness Increases")
plt.xlabel("Constraint Tightness (t)")
plt.ylabel("Value")
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.savefig("NC_AC1_Average_Metrics.png", dpi=300)
plt.close()

# -----------------------------
# FIGURE 2: CPU Comparison
# -----------------------------
plt.figure(figsize=(8, 5))

plt.plot(df["t"], df["CPU"], label="NC + AC1", linewidth=2)
plt.plot(df["t"], df["CPU.1"], label="NC + AC3", linewidth=2)
plt.plot(df["t"], df["CPU.2"], label="NC + AC2001", linewidth=2)

plt.title("CPU Time vs Constraint Tightness")
plt.xlabel("Constraint Tightness (t)")
plt.ylabel("CPU Time (seconds)")
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.savefig("CPU_Comparison.png", dpi=300)
plt.close()

print("Graphs generated successfully")
