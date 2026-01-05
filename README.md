# ECG-Analysis
This project is designed to build a system that observes reliability of healthcare technology advances. Human physiological signals differ across all human beings but may have similar waveform behavior that implies a consistent diagnosis. This ECG rhythm analysis pipeline using MIT-BIH data, combines signal processing, ectopy burden metrics, HRV analysis, and non-parametric statistical testing to differentiate normal, abnormal, and alarming rhythms.

# Dataset
- Source: MIT-BIH Arrhythmia Database (Moody GB, Mark RG. The impact of the MIT-BIH Arrhythmia Database. IEEE Eng in Med and Biol 20(3):45-50 (May-June 2001). (PMID: 11446209))
- Sampling rate: 360 Hz
- Annotations: Beat-level rhythm labels (QRS annotations)
- Windowing: Single 5-minute segment per record 
- Each ECG record contributes one independent measurement per metric, preserving statistical independenc

# Objectives
1. Extract clinically meaningful rhythm metrics from annotated ECG data
2. Apply quality control logic to ensure physiologically valid measurements
3. Compare rhythm classes using statistically appropriate, non-parametric methods
4. Evaluate which metrics meaningfully separate normal, abnormal, and high-risk rhythms

# Feature Extraction
**Metrics were computed using annotation timing and RR-interval analysis:**
- V % of all beats (5 min): Ventricular ectopy burden
- A % of all beats (5 min): Atrial ectopy burden
- R-R SDNN: Heart-rate variability (standard deviation of RR intervals)
- Median BPM: Robust heart-rate estimate
- R-R Mode: Most frequent RR interval as some samples were multimodal

# Tools Utilized
  # Software
    -Python
    -Excel (Utilized to sift through tabulated measurements to determine measurement threshholds and ensure classifications deteremined by code aligned with plots created)
  # Libraries
    -NumPy
    -Pandas
    -SciPy
    -WFDB
    -Matplotlib
    -scikit-posthocs
    -os
# Example Plot
<img width="4500" height="1500" alt="103_ECG20s_RR5min" src="https://github.com/user-attachments/assets/4c71ae8d-f754-434b-82bb-37007facf88e" />

# Rhythm Classification
**Records were categorized into three rhythm states:**
- Normal: Low ectopy burden, low variability
- Abnormal: Transitional rhythms with mixed characteristics
- Alarming: High ectopy burden and/or elevated variability
A balanced subset (4 records per class) was manually curated for focused statistical evaluation, while analyses were also repeated on the full classified dataset.

# Limitations
- This analysis is exploratory and intended for methodological demonstration
- Sample sizes are limited; results should be interpreted accordingly
- Future work could include windowed analysis, larger cohorts, or model-based classification
