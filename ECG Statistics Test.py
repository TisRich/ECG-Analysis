# -*- coding: utf-8 -*-
"""
Created on Wed Dec 31 10:02:46 2025

@author: tisri
"""
import pandas as pd
from scipy.stats import kruskal
import scikit_posthocs as sp

# Baseline

ALPHA = 0.05

Classified_path = r"C:\Users\tisri\Downloads\mit-bih-arrhythmia-database-1.0.0\mit-bih-arrhythmia-database-1.0.0\ECG Plot Images\Measurements_Classified.xlsx"

# Selected records from plot analysis to verify classification from ECG Classification code
Normal = [234, 220, 121, 116]
Abnormal = [223, 221, 210, 118]
Alarming= [208, 207, 119, 114]

METRICS = {
    "V % of all beats (5min)": "V%",
    "R-R SDNN": "SDNN"
}


# Load data

df = pd.read_excel(Classified_path)

# Keep only selected records
sel = df[df["Record"].isin(Normal + Abnormal + Alarming)].copy()

# Assigning class labels
sel.loc[sel["Record"].isin(Normal), "Class"] = "Normal"
sel.loc[sel["Record"].isin(Abnormal), "Class"] = "Abnormal"
sel.loc[sel["Record"].isin(Alarming), "Class"] = "Alarming"

for metric in ["V % of all beats (5min)", "R-R SDNN"]:

    if metric == "V % of all beats (5min)":
        short_name = "V%"
    else:
        short_name = "SDNN"
    

    print(f"\nTesting {short_name}")


    # RANKING
    sel["Rank"] = sel[metric].rank(method="average")

    print("\nPer-record ranks:")
    print(
        sel[["Record", "Class", metric, "Rank"]]
        .sort_values("Rank")
        .to_string(index=False)
    )

    print("\nMean rank per group:")
    print(sel.groupby("Class")["Rank"].mean().round(2).to_string())


    # KRUSKAL–WALLIS
    g_normal = sel.loc[sel["Class"] == "Normal", metric]
    g_abnormal = sel.loc[sel["Class"] == "Abnormal", metric]
    g_alarming = sel.loc[sel["Class"] == "Alarming", metric]

    H, p = kruskal(g_normal, g_abnormal, g_alarming)

    print(f"\nKruskal–Wallis on {short_name}: H = {H:.3f}, p = {p:.5f}")

    if p <= ALPHA:
        print("Significant at α = 0.05")
        
        # DUNN POST-HOC
        print("\nDunn post-hoc (Bonferroni-corrected p-values):")
        dunn = sp.posthoc_dunn(
            sel,
            val_col=metric,
            group_col="Class",
            p_adjust="bonferroni"
        )
        print(dunn)
    else:
        print("Not significant at α = 0.05")

   
