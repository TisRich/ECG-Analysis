# -*- coding: utf-8 -*-
"""
Created on Mon Dec 29 16:03:46 2025

@author: tisri
"""

import os
import pandas as pd



# Data input and output files

Analyzed_data = r"C:\Users\tisri\Downloads\mit-bih-arrhythmia-database-1.0.0\mit-bih-arrhythmia-database-1.0.0\ECG Plot Images\Measurements.xlsx"
Classify_fold =  r"C:\Users\tisri\Downloads\mit-bih-arrhythmia-database-1.0.0\mit-bih-arrhythmia-database-1.0.0\ECG Plot Images"

# Make sure output folder exists
os.makedirs(Classify_fold, exist_ok=True)


# Data thresholds

RR_MIN_Norm = 0.6
RR_MAX_Norm = 1.2
# Cite: https://emedicine.medscape.com/article/2172196-overview?form=fpf

SDNN_Norm_MAX = 0.15
SDNN_ABNorm_MAX = 0.20

V_NORMAL_MAX = 6.5           # percent determined by observing percentile split in the Measurements excel
A_NORMAL_MAX = 0.4           # percent determined by observing percentile split in the Measurements excel

V_ABN_MIN, V_ABN_MAX = 6.5, 16.0
A_ABN_MIN, A_ABN_MAX = 0.4, 3.0

HR_NORM_MIN= 60    #Average minimum heart rate for a healthy adult
HR_NORM_MAX= 100   #Average maximum heart rate for a healthy adult


BPM_DIFF_MAX = 4.0 # determined by observing BPM difference in the Measurements excel


# Load Data

Data_Src = pd.read_excel(Analyzed_data)



# Calculating the absolute value of the difference between Sanity Check of BPM and Median BPM

Data_Src["BPM_diff"] = (Data_Src["Sanity HR"] - Data_Src["Median BPM"]).abs()



# Classification logic

def classify_row(r):
    sdnn = r["R-R SDNN"]
    rr_mode = r["R-R Mode"]
    v_pct = r["V % of all beats (5min)"]
    a_pct = r["A % of all beats (5min)"]
    bpm_diff = r["BPM_diff"]
    HR= r["Median BPM"]


    if bpm_diff > BPM_DIFF_MAX:
        return "Exclude (BPM_diff)"

    # Normal Arrythmia
    if (
        (HR_NORM_MIN<= HR <= HR_NORM_MAX)
        and (sdnn <= SDNN_Norm_MAX)
        and (RR_MIN_Norm <= rr_mode <= RR_MAX_Norm)
        and (v_pct < V_NORMAL_MAX)
        and (a_pct < A_NORMAL_MAX)
    ):
        return "Normal"

    # Abnormal Arrythmia
    if (
        ((SDNN_Norm_MAX < sdnn <= SDNN_ABNorm_MAX))
        or (V_ABN_MIN <= v_pct <= V_ABN_MAX)
        or (A_ABN_MIN <= a_pct <= A_ABN_MAX)
    ):
        return "Abnormal"

    # Otherwise Alarming Arrythmia
    return "Alarming"

Data_Src["Class"] = Data_Src.apply(classify_row, axis=1)


# Output: summary + separate sheets

summary = (
   Data_Src.groupby("Class")
      .agg(
          n=("Record", "count"),
          sdnn_mean=("R-R SDNN", "mean"),
          v_mean=("V % of all beats (5min)", "mean"),
          a_mean=("A % of all beats (5min)", "mean"),
          bpm_diff_mean=("BPM_diff", "mean")
      )
      .reset_index()
)

normal_df = Data_Src[Data_Src["Class"] == "Normal"].copy()
abnormal_df = Data_Src[Data_Src["Class"] == "Abnormal"].copy()
alarming_df = Data_Src[Data_Src["Class"] == "Alarming"].copy()
excluded_df = Data_Src[Data_Src["Class"].str.startswith("Exclude")].copy()

# Creating Excel Sheet
Classified_path = os.path.join(Classify_fold, "Measurements_Classified.xlsx")

with pd.ExcelWriter(Classified_path, engine="openpyxl") as writer:
    Data_Src.to_excel(writer, index=False, sheet_name="All Classified")
    summary.to_excel(writer, index=False, sheet_name="Summary")
    normal_df.to_excel(writer, index=False, sheet_name="Normal")
    abnormal_df.to_excel(writer, index=False, sheet_name="Abnormal")
    alarming_df.to_excel(writer, index=False, sheet_name="Alarming")
    excluded_df.to_excel(writer, index=False, sheet_name="Excluded")

print("Saved:", os.path.abspath(Classified_path))
print(summary)
