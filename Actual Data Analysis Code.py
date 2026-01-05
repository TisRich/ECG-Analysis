# -*- coding: utf-8 -*-
"""
Created on Sun Dec 28 15:49:33 2025

@author: tisri
"""

import os
import wfdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy
from scipy import stats
from openpyxl.utils import get_column_letter


# 1) Paths

sampleecg_data = r"C:\Users\tisri\Downloads\mit-bih-arrhythmia-database-1.0.0\mit-bih-arrhythmia-database-1.0.0\Project ECG data"
# Data Citation: Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database.
# IEEE Eng in Med and Biol 20(3):45-50 (May-June 2001). (PMID: 11446209)
plot_dir = r"C:\Users\tisri\Downloads\mit-bih-arrhythmia-database-1.0.0\mit-bih-arrhythmia-database-1.0.0\ECG Plot Images"
ANNOT_EXT = "atr"

# Ensure output folder exists
os.makedirs(plot_dir, exist_ok=True)


# Empty array to collect data

rows = []


# 2) List of sample data sorted and read for analysis

records = sorted([f[:-4] for f in os.listdir(sampleecg_data) if f.endswith(".hea")])


# 3) Plot condition settings

seconds = 20     # For ECG plot
RR_MINUTES = 5   # For RR plot + V/A counts (5-minute window)
# Citation validating choice for 5 minutes as a reliable time to analyze short term data:
# European Heart Journal (1996) 17, 354–381 guidelines heart rate variability. (n.d.). https://www.escardio.org/static-file/Escardio/Guidelines/Scientific-Statements/guidelines-Heart-Rate-Variability-FT-1996.pdf 


# 4) Data Analysis

for rec in records:
    rec_path = os.path.join(sampleecg_data, rec)  # path used to read the record data

    try:
        r = wfdb.rdrecord(rec_path)
        ann = wfdb.rdann(rec_path, ANNOT_EXT)

        ecg = r.p_signal[:, 0]
        fs = float(r.fs)

        # ECG segment (20 sec)
        n = min(int(seconds * fs), len(ecg))
        t = np.arange(n) / fs

        # Beats within first 20 seconds (for plot with annotations)
        beats_in_20s = ann.sample < n
        qrs_samples_20s = ann.sample[beats_in_20s].astype(int)
        qrs_symbols_20s = np.array(ann.symbol)[beats_in_20s]
        qrs_times_20s = qrs_samples_20s / fs
        qrs_amp_20s = ecg[qrs_samples_20s]

        # RR histogram window (5 min)
        rr_end_sample = int(RR_MINUTES * 60 * fs)
        beat_samples = ann.sample[ann.sample <= rr_end_sample]
        beat_times = beat_samples / fs

        rr = np.diff(beat_times)
        rr_clean = rr[(rr > 0.3) & (rr < 2.0)]

        num_rr_intervals = int(len(rr_clean))

        beats_5min = int(len(beat_samples))
        HR_sec = beats_5min / RR_MINUTES  # Secondary check for HR consistency

        rr_sdnn = float(np.std(rr_clean, ddof=1)) 

      
        rr_mode_cal = stats.mode(rr_clean) 
        rr_mode = float(rr_mode_cal.mode[0])

        # Mean BPM 
        mean_rr = float(np.mean(rr_clean))
        bpm_mean = int(60.0 / mean_rr) 

        # Median BPM
        med_rr = float(np.median(rr_clean)) 
        bpm_median = int(60.0 / med_rr)

      
        # V & A counts over first 5 minutes
       
        symbols_5min = np.array(ann.symbol)[ann.sample <= rr_end_sample]
        total_beats_5min = int(len(symbols_5min))

        V_count_5min = int(np.sum(symbols_5min == "V"))
        A_count_5min = int(np.sum(symbols_5min == "A"))

        V_percent_all_5min = (100.0 * V_count_5min / total_beats_5min)
        A_percent_all_5min = (100.0 * A_count_5min / total_beats_5min) 

        
        # Table creation
       
        rows.append({
            "Record": int(rec),
            "R-R SDNN": rr_sdnn,
            "R-R Mode": float(rr_mode),
            "Median BPM": bpm_median,
            "Mean BPM": bpm_mean,
            "Sanity HR": HR_sec,
            "Num RR Intervals": num_rr_intervals,
            "Total beats (5min)": total_beats_5min,
            "V beats (5min)": V_count_5min,
            "A beats (5min)": A_count_5min,
            "V % of all beats (5min)": V_percent_all_5min,
            "A % of all beats (5min)": A_percent_all_5min
        })

        
        # One combined figure with 3 subplots
       
        fig, axes = plt.subplots(3, 1, figsize=(30, 10))

        # (1) ECG plot
        axes[0].plot(t, ecg[:n])
        axes[0].set_title(f"ECG Record {rec} — First {seconds} seconds")
        axes[0].set_xlabel("Time (s)")
        axes[0].set_ylabel("Amplitude (mV)")

        # (2) RR histogram plot
        axes[1].hist(rr_clean, bins=30, edgecolor="black")
        if np.isnan(rr_sdnn):
            axes[1].set_title(f"RR Histogram — First {RR_MINUTES} minutes | HR={bpm_median} | SDNN=NaN")
        else:
            axes[1].set_title(f"RR Histogram — First {RR_MINUTES} minutes | HR={bpm_median} | SDNN={rr_sdnn:.3f} s")
        
        axes[1].set_xlabel("RR Interval (s)")
        axes[1].set_ylabel("Count")

        # (3) ECG with QRS + V/A labels + legend
        axes[2].plot(t, ecg[:n], linewidth=1, label="ECG")

        isV = (qrs_symbols_20s == "V")
        isA = (qrs_symbols_20s == "A")
        isOther = ~(isV | isA)

        axes[2].scatter(qrs_times_20s[isOther], qrs_amp_20s[isOther], s=20, label="Other beats")
        axes[2].scatter(qrs_times_20s[isV], qrs_amp_20s[isV], s=60, marker="*", label="V beats")
        axes[2].scatter(qrs_times_20s[isA], qrs_amp_20s[isA], s=60, marker="^", label="A beats")

        axes[2].set_title(f"{rec} — ECG {seconds}s with V/A labels")
        axes[2].set_xlabel("Time (s)")
        axes[2].set_ylabel("Amplitude (mV)")

        for x, y, sym in zip(qrs_times_20s, qrs_amp_20s, qrs_symbols_20s):
            if sym in ("V", "A"):
                axes[2].text(x, y, sym, fontsize=10, ha="right", va="top")

        axes[2].legend(loc="upper right")

        fig.tight_layout()

        # Save plot
        save_path = os.path.join(plot_dir, f"{rec}_ECG20s_RR{RR_MINUTES}min.png")
        fig.savefig(save_path, dpi=150)
        plt.close(fig)

        print(f"Saved plot for record {rec}")

    except Exception as e:
        print(f"Skipping record {rec} due to error: {e}")


# Build DataFrame

Sample_ID = pd.DataFrame(rows)


# Export to Excel using openpyxl

excel_path = os.path.join(plot_dir, "Measurements.xlsx")
with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    Sample_ID.to_excel(writer, index=False, sheet_name="Measurements")
    ws = writer.book["Measurements"]
    ws.freeze_panes = "A2"

    # Auto-size columns
    for col_idx, col_name in enumerate(Sample_ID.columns, start=1):
        max_len = max(len(str(col_name)), *(len(str(v)) for v in Sample_ID[col_name].values))
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 2, 40)

print(Sample_ID)
print("Excel saved to:", excel_path)
print("Plot directory exists:", os.path.exists(plot_dir))
print("Plot directory path:", plot_dir)

