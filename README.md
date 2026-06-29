# Longitudinal EHR Analysis with Linear Mixed-Effects Models

This project demonstrates how to analyze repeated clinical measurements from real electronic health record (EHR) data using a linear mixed-effects model (LMM). The example uses the MIMIC-IV Clinical Database Demo v2.2 and studies ICU heart-rate trajectories during the first 72 hours after ICU admission.

The goal is to provide a beginner-friendly but statistically rigorous workflow for transforming raw EHR tables into long-format longitudinal data, visualizing individual trajectories, and fitting a patient-level random-intercept and random-slope model.

## Abstract

This project is a reproducible longitudinal EHR analysis built for a research portfolio. Using the MIMIC-IV Clinical Database Demo v2.2, I extracted repeated ICU heart-rate measurements, linked them with ICU stay and patient demographic tables, converted the data into long format, and fitted a linear mixed-effects model with patient-level random intercepts and random slopes. The analysis demonstrates end-to-end skills in clinical data wrangling, longitudinal study design, statistical modeling, model interpretation, and reproducible notebook reporting. The results are interpreted as exploratory associations rather than causal effects because the dataset is observational and limited to the public demo sample.

## Project Overview

This analysis asks:

> Among ICU patients in the MIMIC-IV demo database, are time since ICU admission, age, and ICU care-setting category associated with repeated heart-rate measurements?

The outcome is bedside heart rate from ICU chart events:

- `itemid = 220045`
- label: `Heart Rate`
- source table: `icu/chartevents.csv.gz`

The notebook organizes the project in a research-paper style:

1. Background
2. Objective
3. Design
4. Setting
5. Participants
6. Exposure / Grouping Variable
7. Measurements
8. Results
9. Limitation
10. Conclusion

## Skills Demonstrated

This repository is designed to complete a small but realistic research-style EHR analysis in practice: 

- link multiple clinical database tables using patient and ICU-stay identifiers
- construct a model-ready long-format dataset from raw EHR events
- define a clinically interpretable analysis window and outcome variable
- visualize patient-level longitudinal trajectories
- fit and interpret a random-intercept and random-slope mixed-effects model
- evaluate model diagnostics with residual and Q-Q plots
- communicate assumptions, limitations, and non-causal interpretation clearly
- build a reproducible Jupyter notebook and supporting Python script

## Why Heart Rate in the First 72 Hours?

ICU heart rate during the first 72 hours after admission was selected because it is both clinically meaningful and methodologically useful for longitudinal EHR analysis.

Heart rate is one of the most frequently measured vital signs in intensive care. It reflects acute physiologic stress, early clinical instability, and patient response during a period of close monitoring. In the MIMIC-IV demo data, heart-rate measurements are dense enough to construct patient-level trajectories with multiple observations per patient.

The first 72 hours after ICU admission provide a focused early-care window. This period captures the most intensive phase of monitoring while reducing complications introduced by highly variable ICU lengths of stay, transfers, discharge timing, and later treatment pathways. Statistically, this makes the analysis easier to interpret as an early ICU trajectory study.

This outcome is also well suited for demonstrating mixed-effects modeling. Repeated heart-rate measurements from the same patient are correlated, and patients may differ in both baseline heart rate and rate of change over time. A random-intercept and random-slope LMM directly addresses these features.

## Repository Contents

```text
.
|-- longitudinal_analysis.ipynb          # Main notebook with narrative, code, figures, and model output
|-- longitudinal_analysis.py             # Script that generates the notebook structure
|-- README.md                            # Project overview and reproducibility guide
|-- requirements.txt                     # Python package dependencies
`-- .gitignore                           # Excludes data, caches, and local runtime files
```

The main analysis is in `longitudinal_analysis.ipynb`. The raw MIMIC-IV demo files are not intended to be committed to this repository. They should be downloaded separately from PhysioNet and placed locally in the expected folder structure.

## Data Source

This project uses the MIMIC-IV Clinical Database Demo v2.2, an openly available de-identified subset of MIMIC-IV.

Official project page:

https://physionet.org/content/mimic-iv-demo/

### How to Download the Data from PhysioNet

1. Visit the MIMIC-IV demo project page on PhysioNet:

```text
https://physionet.org/content/mimic-iv-demo/
```

2. Review the project description, citation instructions, and license terms.

3. Download the MIMIC-IV Clinical Database Demo v2.2 files.

4. Place the extracted folder at the project root:

```text
mimic-iv-clinical-database-demo-2.2/
```

5. Confirm that the following files exist:

```text
mimic-iv-clinical-database-demo-2.2/hosp/patients.csv.gz
mimic-iv-clinical-database-demo-2.2/icu/icustays.csv.gz
mimic-iv-clinical-database-demo-2.2/icu/chartevents.csv.gz
mimic-iv-clinical-database-demo-2.2/icu/d_items.csv.gz
```

Citation and license requirements should be checked directly on PhysioNet before redistribution or publication. For a public GitHub repository, the recommended practice is to commit the code, notebook, README, and dependency files only, while excluding the downloaded MIMIC-IV data files.

## Methods

### Study Design

This is a retrospective longitudinal EHR analysis. Repeated heart-rate measurements are extracted from ICU chart events and converted into long format, where each row represents one patient-time observation.

### Long-Format Construction Pipeline

The analytic dataset is constructed from multiple linked MIMIC-IV demo tables:

```text
hosp/patients.csv.gz
    -> subject-level demographics, including anchor_age

icu/icustays.csv.gz
    -> ICU admission time, stay_id, and first_careunit

icu/chartevents.csv.gz + icu/d_items.csv.gz
    -> filter itemid 220045, the true bedside Heart Rate measurement

Merge on subject_id and stay_id
    -> compute Time = charttime - ICU intime, measured in hours
    -> keep observations from 0 to 72 hours after ICU admission
    -> retain Patient_ID, Time, Outcome, Age, and Careunit_Group
```

This produces one row per patient-time observation, which is the standard structure needed for mixed-effects longitudinal modeling.

### Long-Format Data Structure

The model-ready dataset contains:

```text
Patient_ID, Time, Outcome, Age, Careunit_Group
```

Definitions:

- `Patient_ID`: MIMIC-IV `subject_id`
- `Time`: hours since ICU admission
- `Outcome`: heart rate in beats per minute
- `Age`: MIMIC-IV `anchor_age`
- `Careunit_Group`: ICU care-setting proxy derived from `first_careunit`

Important note: `Careunit_Group` is not a randomized treatment. It is a care-setting grouping variable that compares `Surgical ICU` with `Medical/Other ICU`.

### Statistical Model

The analysis fits a linear mixed-effects model using `statsmodels`:

```python
Outcome ~ Time + Age + Careunit_Group
```

Random effects:

- patient-specific random intercept
- patient-specific random slope for time

This model accounts for the fact that repeated measurements from the same patient are correlated.

## Key Outputs

The notebook produces:

- descriptive statistics for the analytic cohort
- a spaghetti plot of patient-level heart-rate trajectories
- a full `statsmodels` mixed model summary
- a fixed-effects table with coefficients and p-values
- automatic text interpretation of statistical significance
- residual-vs-fitted, residual histogram, and Q-Q diagnostic plots

In the current run, the final analytic dataset includes:

- 100 unique patients
- 140 ICU stays
- 7,864 heart-rate observations

## How to Run

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd <your-repository-folder>
```

### 2. Install Dependencies

Recommended Python packages:

```bash
pip install pandas numpy matplotlib statsmodels nbformat jupyter
```

If you use conda:

```bash
conda create -n ehr-lmm python=3.11
conda activate ehr-lmm
pip install pandas numpy matplotlib statsmodels nbformat jupyter
```

### 3. Add the MIMIC-IV Demo Data

Download the MIMIC-IV demo from PhysioNet and place the extracted folder at the project root:

```text
mimic-iv-clinical-database-demo-2.2/
```

The notebook expects files such as:

```text
mimic-iv-clinical-database-demo-2.2/hosp/patients.csv.gz
mimic-iv-clinical-database-demo-2.2/icu/icustays.csv.gz
mimic-iv-clinical-database-demo-2.2/icu/chartevents.csv.gz
mimic-iv-clinical-database-demo-2.2/icu/d_items.csv.gz
```

### 4. Open the Notebook

```bash
jupyter notebook longitudinal_analysis.ipynb
```

Then run all cells from top to bottom.

### 5. Regenerate the Notebook

The notebook can also be regenerated from the Python script:

```bash
python longitudinal_analysis.py
```


## Limitations

This project is intended as an educational and reproducible demonstration. It should not be interpreted as a definitive clinical study.

Main limitations:

- The MIMIC-IV demo contains only a small subset of patients.
- `Careunit_Group` is a care-setting proxy, not a randomized intervention.
- Heart-rate measurements are irregularly sampled in routine clinical care.
- The model does not adjust for illness severity, medications, ventilation status, diagnoses, or time-varying confounding.
- Results should be interpreted as exploratory associations.

## Suggested GitHub Topics

Recommended repository tags:

```text
ehr
clinical-data-science
longitudinal-data-analysis
mixed-effects-model
statsmodels
mimic-iv
biostatistics
healthcare-ai
python
jupyter-notebook
```

## Covering Contents

After working through this project, some skills are covered

- identify repeated measurements in EHR data
- construct a long-format analytic dataset
- create a spaghetti plot for patient trajectories
- fit a random-intercept and random-slope LMM
- interpret fixed-effect coefficients and p-values
- explain why mixed models are useful for longitudinal clinical data

## Disclaimer

This repository is for educational and research-methods demonstration purposes only. It is not medical advice and should not be used to guide clinical decision-making.
