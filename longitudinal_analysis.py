import textwrap
from pathlib import Path

import nbformat as nbf
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
MIMIC_DIR = BASE_DIR / "mimic-iv-clinical-database-demo-2.2"
NOTEBOOK_PATH = BASE_DIR / "longitudinal_analysis.ipynb"
OUTPUT_CSV = BASE_DIR / "mimic_heart_rate_long_format.csv"


def build_notebook(notebook_path: Path = NOTEBOOK_PATH) -> Path:
    nb = nbf.v4.new_notebook()
    cells = []

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                # Longitudinal Analysis of ICU Heart Rate Trajectories in the MIMIC-IV Demo Database

                This notebook is written in the style of a concise English research analysis. It uses real
                electronic health record data from the MIMIC-IV Clinical Database Demo v2.2 and applies a
                linear mixed-effects model to repeated ICU heart-rate measurements.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                import numpy as np
                import pandas as pd
                import matplotlib.pyplot as plt
                import statsmodels.api as sm
                import statsmodels.formula.api as smf
                from IPython.display import Markdown, display

                pd.set_option("display.max_columns", 50)
                pd.set_option("display.width", 120)
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 1. Background

                Heart rate is one of the most frequently recorded physiologic variables in intensive care
                electronic health records (EHRs). Because heart rate is measured repeatedly and irregularly
                within the same patient, standard linear regression is not appropriate: repeated observations
                from the same individual are correlated, and patients may differ both in their baseline heart
                rate and in their rate of change over time.

                Linear mixed-effects models (LMMs) provide a natural framework for this setting. They allow
                fixed effects to estimate average associations across the cohort while random effects account
                for patient-level heterogeneity in baseline values and longitudinal slopes.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 2. Objective

                To evaluate whether time since ICU admission, age, and ICU-care-unit category are associated
                with longitudinal heart-rate measurements among patients in the MIMIC-IV demo database, while
                accounting for repeated measurements within patients using a random-intercept and random-slope
                linear mixed-effects model.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 3. Design

                Retrospective longitudinal cohort analysis using de-identified EHR data. Repeated heart-rate
                measurements were organized into long format, with one row per patient-time observation.

                The analytic model was:

                `Heart rate ~ Time since ICU admission + Age + ICU care-unit group`

                Patient-specific random intercepts and random slopes for time were included to capture
                between-patient differences in baseline heart rate and temporal trajectory.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 4. Setting

                The analysis uses the MIMIC-IV Clinical Database Demo v2.2, an openly available subset of
                de-identified hospital and ICU EHR records derived from Beth Israel Deaconess Medical Center.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                f"""
                from pathlib import Path

                base_dir = Path(r"{MIMIC_DIR}")
                hosp_dir = base_dir / "hosp"
                icu_dir = base_dir / "icu"

                patients = pd.read_csv(hosp_dir / "patients.csv.gz", compression="gzip")
                icustays = pd.read_csv(icu_dir / "icustays.csv.gz", compression="gzip")
                chartevents = pd.read_csv(icu_dir / "chartevents.csv.gz", compression="gzip")
                d_items = pd.read_csv(icu_dir / "d_items.csv.gz", compression="gzip")

                source_summary = pd.DataFrame(
                    {{
                        "Table": ["patients", "icustays", "chartevents", "d_items"],
                        "Rows": [len(patients), len(icustays), len(chartevents), len(d_items)],
                        "Columns": [patients.shape[1], icustays.shape[1], chartevents.shape[1], d_items.shape[1]],
                    }}
                )
                display(source_summary)
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 5. Participants

                Eligible participants were ICU patients in the demo database with at least one valid heart-rate
                measurement in `chartevents` during the first 72 hours after ICU admission. Heart-rate values
                were restricted to a plausible physiologic range of 20 to 250 beats per minute.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                # Select true bedside heart-rate measurements only.
                # Itemid 220045 is "Heart Rate"; alarm-threshold items are intentionally excluded.
                hr_itemid = 220045
                hr_item_label = d_items.loc[d_items["itemid"].eq(hr_itemid), "label"].iloc[0]
                hr = chartevents.loc[chartevents["itemid"].eq(hr_itemid), ["subject_id", "hadm_id", "stay_id", "charttime", "valuenum"]].copy()
                hr = hr.dropna(subset=["valuenum", "charttime"])
                hr["charttime"] = pd.to_datetime(hr["charttime"])
                hr["Outcome"] = pd.to_numeric(hr["valuenum"], errors="coerce")
                hr = hr.dropna(subset=["Outcome"])

                # Keep plausible heart-rate values only
                hr = hr[(hr["Outcome"] >= 20) & (hr["Outcome"] <= 250)]
                print(f"Heart-rate item ID used: {hr_itemid} ({hr_item_label})")
                print(f"Valid heart-rate observations before ICU-time restriction: {len(hr):,}")
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 6. Exposure / Grouping Variable

                This is an observational EHR analysis and does not evaluate a randomized intervention. To
                preserve a clinically interpretable model structure, the analysis includes a binary grouping
                variable derived from the first ICU care unit. Stays in surgical intensive care units are
                classified as `Surgical ICU`; all other ICU locations are classified as `Medical/Other ICU`.

                This variable is named `Careunit_Group` to avoid implying a randomized treatment or causal
                intervention.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                # Attach patient age and a binary ICU care-unit grouping variable.
                demo = (
                    icustays.merge(patients[["subject_id", "anchor_age"]], on="subject_id", how="left")
                    .sort_values(["subject_id", "intime"])
                    .drop_duplicates(subset=["subject_id", "stay_id"])
                )

                demo["Careunit_Group"] = demo["first_careunit"].str.contains("SICU|TSICU", case=False, na=False)
                demo["Careunit_Group"] = demo["Careunit_Group"].map({False: "Medical/Other ICU", True: "Surgical ICU"})

                df = hr.merge(
                    demo[["subject_id", "stay_id", "anchor_age", "first_careunit", "Careunit_Group", "intime"]],
                    on=["subject_id", "stay_id"],
                    how="inner"
                )

                df["Patient_ID"] = df["subject_id"].astype(str)
                df["Age"] = pd.to_numeric(df["anchor_age"], errors="coerce")
                df["Time"] = (df["charttime"] - pd.to_datetime(df["intime"])).dt.total_seconds() / 3600.0
                df = df[(df["Time"] >= 0) & (df["Time"] <= 72)]
                df = df[["Patient_ID", "Time", "Outcome", "Age", "Careunit_Group", "subject_id", "stay_id", "charttime", "first_careunit"]]
                df = df.sort_values(["Patient_ID", "Time"]).reset_index(drop=True)

                required = ["Patient_ID", "Time", "Outcome", "Age", "Careunit_Group"]
                if df[required].isna().any().any():
                    raise ValueError("Missing values remain in required analytic columns.")

                df[required].to_csv("mimic_heart_rate_long_format.csv", index=False)
                display(df[required].head(10))
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 7. Measurements

                The primary outcome was heart rate in beats per minute. Time was measured as hours since ICU
                admission and truncated to the first 72 hours to focus on early ICU physiology. Age was taken
                from the MIMIC-IV `anchor_age` field.

                The long-format analytic dataset contains the required modeling tuple:

                `Patient_ID, Time, Outcome`

                and includes additional covariates:

                `Age, Careunit_Group`
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ### Long-Format Construction Logic

                The raw MIMIC-IV demo tables are linked and reshaped into an analytic longitudinal dataset as follows:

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

                This structure gives one row per patient-time observation, which is the standard format for
                mixed-effects longitudinal modeling.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                participant_summary = pd.DataFrame(
                    {
                        "Metric": [
                            "Unique patients",
                            "Unique ICU stays",
                            "Heart-rate observations",
                            "Median observations per patient",
                            "Mean age",
                            "Median follow-up time, hours",
                        ],
                        "Value": [
                            df["Patient_ID"].nunique(),
                            df["stay_id"].nunique(),
                            len(df),
                            df.groupby("Patient_ID").size().median(),
                            round(df["Age"].mean(), 1),
                            round(df["Time"].median(), 1),
                        ],
                    }
                )
                display(participant_summary)

                descriptive_by_group = (
                    df.groupby("Careunit_Group")
                    .agg(
                        patients=("Patient_ID", "nunique"),
                        observations=("Outcome", "size"),
                        mean_age=("Age", "mean"),
                        mean_heart_rate=("Outcome", "mean"),
                        sd_heart_rate=("Outcome", "std"),
                    )
                    .round(2)
                )
                display(descriptive_by_group)
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                # Spaghetti plot
                plt.figure(figsize=(10, 6))
                for pid, g in df.groupby("Patient_ID"):
                    plt.plot(g["Time"], g["Outcome"], marker="o", alpha=0.25, linewidth=1)
                plt.title("Spaghetti Plot of ICU Heart Rate by Patient")
                plt.xlabel("Time since ICU admission (hours)")
                plt.ylabel("Heart Rate")
                plt.grid(alpha=0.2)
                plt.tight_layout()
                plt.show()
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 8. Results

                The mixed-effects model below estimates the average association of time since ICU admission,
                age, and ICU care-unit group with repeated heart-rate values. Random intercepts and random
                slopes for time are specified at the patient level.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                # Fit mixed linear model with random intercept and random slope
                model = smf.mixedlm(
                    "Outcome ~ Time + Age + Careunit_Group",
                    data=df,
                    groups=df["Patient_ID"],
                    re_formula="~Time"
                )
                result = model.fit(method="lbfgs", reml=False)
                print(result.summary())

                fixed_effects = pd.DataFrame(
                    {
                        "term": result.fe_params.index,
                        "coef": result.fe_params.values,
                        "p_value": [result.pvalues.get(term, np.nan) for term in result.fe_params.index],
                    }
                )
                fixed_effects["statistical_interpretation"] = np.select(
                    [
                        fixed_effects["p_value"] < 0.001,
                        fixed_effects["p_value"] < 0.05,
                    ],
                    [
                        "highly statistically significant",
                        "statistically significant",
                    ],
                    default="not statistically significant",
                )
                display(fixed_effects.round({"coef": 4, "p_value": 4}))
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                # Automatic interpretation of fixed effects
                sentences = []
                for _, row in fixed_effects.iterrows():
                    term = row["term"]
                    coef = row["coef"]
                    pval = row["p_value"]
                    interpretation = row["statistical_interpretation"]
                    direction = "higher" if coef > 0 else "lower"
                    if term == "Intercept":
                        continue
                    sentences.append(
                        f"- **{term}** was associated with {direction} heart rate "
                        f"(coefficient {coef:.3f}, p={pval:.4g}); this association was {interpretation}."
                    )

                display(Markdown("### Fixed-Effects Interpretation\\n" + "\\n".join(sentences)))
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ### Model Diagnostics

                The following plots provide a basic check of model fit. The residual-vs-fitted plot assesses
                whether residual variation is roughly centered around zero across fitted values. The histogram
                and Q-Q plot provide a visual check of residual distributional assumptions.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_code_cell(
            textwrap.dedent(
                """
                fitted = result.fittedvalues
                residuals = result.resid

                fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))

                axes[0].scatter(fitted, residuals, alpha=0.25, s=12)
                axes[0].axhline(0, color="black", linewidth=1, linestyle="--")
                axes[0].set_title("Residuals vs Fitted Values")
                axes[0].set_xlabel("Fitted heart rate")
                axes[0].set_ylabel("Residual")

                axes[1].hist(residuals, bins=35, edgecolor="white")
                axes[1].set_title("Residual Distribution")
                axes[1].set_xlabel("Residual")
                axes[1].set_ylabel("Count")

                sm.qqplot(residuals, line="45", fit=True, ax=axes[2])
                axes[2].set_title("Q-Q Plot of Residuals")

                plt.tight_layout()
                plt.show()

                display(
                    Markdown(
                        "The diagnostics are intended as a screening step rather than a formal proof of model adequacy. "
                        "Visible skewness, heavy tails, or residual patterns would motivate sensitivity analyses or alternative model specifications."
                    )
                )
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 9. Limitation

                This analysis is intended as a reproducible demonstration rather than a definitive clinical
                study. First, the MIMIC-IV demo contains only a small subset of patients, limiting statistical
                precision and generalizability. Second, the `Careunit_Group` variable is a care-setting proxy
                derived from ICU unit type rather than a randomized or clearly defined therapeutic exposure.
                Third, heart-rate measurements in EHR data are irregularly sampled and may reflect clinical
                monitoring intensity as well as underlying physiology. Fourth, the model does not adjust for
                severity of illness, medications, ventilation status, diagnoses, or other time-varying
                confounders.
                """
            ).strip()
        )
    )

    cells.append(
        nbf.v4.new_markdown_cell(
            textwrap.dedent(
                """
                ## 10. Conclusion

                In this longitudinal EHR analysis, ICU heart-rate measurements were successfully organized into
                long format and modeled using a linear mixed-effects model with patient-specific random
                intercepts and random slopes. This framework is appropriate for repeated physiologic
                measurements because it explicitly accounts for within-patient correlation and heterogeneity in
                individual trajectories. Findings from the fixed effects should be interpreted as exploratory
                associations within the MIMIC-IV demo sample rather than causal treatment effects.
                """
            ).strip()
        )
    )

    nb["cells"] = cells

    with open(notebook_path, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    return notebook_path


def build_long_format_csv(output_csv: Path = OUTPUT_CSV) -> Path:
    # Build a small manifest file that points to the real dataset used in the notebook.
    manifest = pd.DataFrame(
        [
            {
                "dataset_name": "MIMIC-IV Clinical Database Demo 2.2",
                "root_path": str(MIMIC_DIR),
                "analysis_target": "ICU heart rate over time",
                "long_format_columns": "Patient_ID, Time, Outcome, Age, Careunit_Group",
            }
        ]
    )
    manifest.to_csv(output_csv, index=False)
    return output_csv


def main():
    if not MIMIC_DIR.exists():
        raise FileNotFoundError(f"Could not find MIMIC-IV demo folder: {MIMIC_DIR}")

    manifest_path = build_long_format_csv()
    notebook_path = build_notebook()
    print(f"Manifest written to: {manifest_path}")
    print(f"Notebook written to: {notebook_path}")


if __name__ == "__main__":
    main()
