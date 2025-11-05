# Read the sweep CSV and produce a few useful plots that "magnify" the power detail.
# The script will create three images in /mnt/data and print their paths.
# - full spectrum (freq MHz vs power dBFS)
# - zoomed view around the noise floor (useful to see tiny variations)
# - centered power (power - median) which often makes small features clearer
#
# This follows your idea of a matplotlib-based approach. It does NOT set custom colors
# (keeps matplotlib defaults) and creates one plot per figure.
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

csv_path = "/home/neeraj/Documents/VScode-stuff/sweep.csv"
out_dir = "/home/neeraj/Documents/VScode-stuff/"
os.makedirs(out_dir, exist_ok=True)

# Read CSV (robust to strings in headers)
df = pd.read_csv(csv_path)
# Try to find expected columns (case-insensitive)
cols = {c.lower(): c for c in df.columns}
if 'freq_hz' in cols:
    freq_col = cols['freq_hz']
elif 'freq' in cols:
    freq_col = cols['freq']
else:
    raise ValueError(f"Couldn't find a frequency column in {csv_path}; found: {df.columns.tolist()}")

if 'power_dbfs' in cols:
    p_col = cols['power_dbfs']
elif 'power' in cols:
    p_col = cols['power']
else:
    raise ValueError(f"Couldn't find a power column in {csv_path}; found: {df.columns.tolist()}")

# Convert to numeric (some CSVs have strings)
df[freq_col] = pd.to_numeric(df[freq_col], errors='coerce')
df[p_col] = pd.to_numeric(df[p_col], errors='coerce')
df = df.dropna(subset=[freq_col, p_col]).reset_index(drop=True)

freq_mhz = df[freq_col].values / 1e6
power_dbfs = df[p_col].values

# Save a small dataframe preview for user
preview_path = os.path.join(out_dir, "sweep_preview.csv")
df.head(200).to_csv(preview_path, index=False)

# 1) Full spectrum
full_path = os.path.join(out_dir, "sweep_full.png")
plt.figure(figsize=(12,4))
plt.plot(freq_mhz, power_dbfs, lw=0.8)
plt.xlabel("Frequency (MHz)")
plt.ylabel("Power (dBFS)")
plt.title("Full sweep: frequency vs power (dBFS)")
plt.grid(ls=":", alpha=0.5)
plt.tight_layout()
plt.savefig(full_path, dpi=150)
plt.close()

# 2) Zoomed view near noise floor
# Heuristic: use percentile to estimate noise floor, then show a window above it
noise_floor = np.percentile(power_dbfs, 5)    # low percentile as approximate floor
ymin = noise_floor - 5.0
ymax = noise_floor + 25.0
# ensure ymin < ymax
if ymin >= ymax:
    ymin = power_dbfs.min() - 1
    ymax = power_dbfs.max() if power_dbfs.max() - power_dbfs.min() < 1e-6 else power_dbfs.min() + 30

zoom_path = os.path.join(out_dir, "sweep_zoom.png")
plt.figure(figsize=(12,4))
plt.plot(freq_mhz, power_dbfs, lw=0.8)
plt.ylim(ymin, ymax)
plt.xlabel("Frequency (MHz)")
plt.ylabel("Power (dBFS)")
plt.title(f"Zoomed: approx noise floor = {noise_floor:.1f} dBFS (showing {ymin:.1f} to {ymax:.1f})")
plt.grid(ls=":", alpha=0.5)

# mark peaks above a threshold (noise_floor + 6 dB)
th = noise_floor + 6.0
peaks_idx, _ = find_peaks(power_dbfs, height=th, distance=3)
# annotate up to 12 peaks
for i, idx in enumerate(peaks_idx[:12]):
    plt.plot(freq_mhz[idx], power_dbfs[idx], marker='o', markersize=3)
    plt.text(freq_mhz[idx], power_dbfs[idx] + 0.5, f"{freq_mhz[idx]:.2f} MHz", fontsize=7, rotation=30, ha="left", va="bottom")

plt.tight_layout()
plt.savefig(zoom_path, dpi=150)
plt.close()

# 3) Centered power view (power minus median) — makes small deviations around baseline easier to see
median_p = np.median(power_dbfs)
centered = power_dbfs - median_p
centered_path = os.path.join(out_dir, "sweep_centered.png")
plt.figure(figsize=(12,4))
plt.plot(freq_mhz, centered, lw=0.8)
plt.xlabel("Frequency (MHz)")
plt.ylabel("Power (dBFS) - median (dB)")
plt.title(f"Centered power (median = {median_p:.2f} dBFS)")
plt.grid(ls=":", alpha=0.5)
plt.tight_layout()
plt.savefig(centered_path, dpi=150)
plt.close()

print("Saved files:")
print(" - Full spectrum: ", full_path)
print(" - Zoomed view:    ", zoom_path)
print(" - Centered view:  ", centered_path)
print(" - CSV preview:    ", preview_path)
