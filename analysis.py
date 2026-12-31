
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf

# ============================================================
# TORODO DATA SCIENCE TASK 4
# DIFFERENCE-IN-DIFFERENCES PROGRAMME EVALUATION
# ============================================================

print("=" * 65)
print("TORODO DATA SCIENCE TASK 4")
print("Difference-in-Differences Programme Evaluation")
print("=" * 65)

os.makedirs("outputs", exist_ok=True)

# ============================================================
# STEP 1: LOAD DATA
# ============================================================

print("\nSTEP 1: DATA LOADED")

electricity = pd.read_csv("village_weekly_kwh.csv")
villages = pd.read_csv("villages.csv")

print("Electricity Data:", electricity.shape)
print("Village Data:", villages.shape)
print(electricity.head())

# ============================================================
# STEP 2: DATA INFORMATION
# ============================================================

print("\nSTEP 2: DATA INFORMATION")

print("\nElectricity Columns:")
print(electricity.columns.tolist())

print("\nMissing Values:")
print(electricity.isnull().sum())

print("\nData Types:")
print(electricity.dtypes)

print("\nVillage Columns:")
print(villages.columns.tolist())

# ============================================================
# STEP 3: DATA CLEANING
# ============================================================

print("\nSTEP 3: DATA CLEANING")

duplicates = electricity.duplicated().sum()
print("Duplicate Rows:", duplicates)

electricity = electricity.drop_duplicates().copy()

def parse_date(value):
    if pd.isna(value):
        return pd.NaT

    value = str(value).strip()

    try:
        if len(value) >= 4 and value[:4].isdigit():
            return pd.to_datetime(value, format="%Y-%m-%d")

        return pd.to_datetime(value, format="%d-%m-%Y")

    except (ValueError, TypeError):
        return pd.NaT

electricity["week_start"] = (
    electricity["week_start"].apply(parse_date)
)

electricity = electricity.dropna(
    subset=["week_start"]
).copy()

print("Cleaned Data Shape:", electricity.shape)
print("First Date:", electricity["week_start"].min())
print("Last Date:", electricity["week_start"].max())

# ============================================================
# STEP 4: CALCULATE ELECTRICITY USAGE
# ============================================================

print("\nSTEP 4: CALCULATE ELECTRICITY USAGE")

valid_usage = (
    (electricity["active_connections"] > 0)
    & (electricity["metering_days"] > 0)
    & (electricity["kwh_sold"] >= 0)
)

electricity["kwh_per_connection_week"] = np.nan

electricity.loc[
    valid_usage,
    "kwh_per_connection_week"
] = (
    electricity.loc[valid_usage, "kwh_sold"] * 7
    /
    (
        electricity.loc[valid_usage, "active_connections"]
        * electricity.loc[valid_usage, "metering_days"]
    )
)

print(
    "Average kWh per Connection per Week:",
    electricity["kwh_per_connection_week"].mean()
)

print(electricity.head())

# ============================================================
# STEP 5: SAVE CLEANED DATA
# ============================================================

print("\nSTEP 5: SAVE CLEANED DATA")

electricity.to_csv(
    "outputs/cleaned_data.csv",
    index=False
)

print("Cleaned data saved successfully!")

# ============================================================
# STEP 6: DATA SUMMARY
# ============================================================

print("\nSTEP 6: DATA SUMMARY")

print("Total Records:", len(electricity))
print("Total Villages:", electricity["village_id"].nunique())

print(
    "Missing Usage Values:",
    electricity["kwh_per_connection_week"].isna().sum()
)

print(
    "Average Usage:",
    electricity["kwh_per_connection_week"].mean()
)

# ============================================================
# STEP 7: MERGE VILLAGE INFORMATION
# ============================================================

print("\nSTEP 7: MERGE VILLAGE INFORMATION")

data = electricity.merge(
    villages,
    on="village_id",
    how="left",
    validate="many_to_one"
)

print("Merged Data Shape:", data.shape)

print("\nApplication Status:")
print(
    villages["application_status"].value_counts()
)

print(
    "Missing Village Metadata:",
    data["application_status"].isna().sum()
)

# ============================================================
# STEP 8: PROGRAMME AND COMPARISON GROUPS
# ============================================================

print("\nSTEP 8: PROGRAMME GROUPS")

data["programme_group"] = np.where(
    data["application_status"] == "programme",
    "Programme",
    "Comparison"
)

print("\nNumber of Villages:")
print(
    data.groupby("programme_group")["village_id"].nunique()
)

print("\nAverage Usage:")
print(
    data.groupby("programme_group")[
        "kwh_per_connection_week"
    ].mean()
)

# ============================================================
# STEP 9: WEEKLY TREND ANALYSIS
# ============================================================

print("\nSTEP 9: WEEKLY TREND ANALYSIS")

weekly_trends = (
    data.groupby(
        ["week_start", "programme_group"]
    )["kwh_per_connection_week"]
    .mean()
    .reset_index()
)

weekly_trends.to_csv(
    "outputs/weekly_group_trends.csv",
    index=False
)

plt.figure(figsize=(12, 6))

for group in ["Programme", "Comparison"]:

    subset = weekly_trends[
        weekly_trends["programme_group"] == group
    ]

    plt.plot(
        subset["week_start"],
        subset["kwh_per_connection_week"],
        label=group
    )

plt.title("Weekly Electricity Usage by Group")
plt.xlabel("Week")
plt.ylabel("kWh per Connection per Week")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("outputs/raw_trends.png")
plt.close()

print("Weekly trend chart saved!")

# ============================================================
# STEP 10: INITIAL DIFFERENCE-IN-DIFFERENCES
# ============================================================

print("\nSTEP 10: INITIAL DIFFERENCE-IN-DIFFERENCES")

programme_date = pd.Timestamp("2026-03-02")

data["period"] = np.where(
    data["week_start"] >= programme_date,
    "After",
    "Before"
)

four_means = data.pivot_table(
    index="programme_group",
    columns="period",
    values="kwh_per_connection_week",
    aggfunc="mean"
)

print("\nFour Group Means:")
print(four_means)

pb = four_means.loc["Programme", "Before"]
pa = four_means.loc["Programme", "After"]

cb = four_means.loc["Comparison", "Before"]
ca = four_means.loc["Comparison", "After"]

programme_change = pa - pb
comparison_change = ca - cb

did_effect = programme_change - comparison_change
did_percentage = did_effect / pb * 100

print("\nINITIAL DID RESULTS")
print("Programme Before:", pb)
print("Programme After:", pa)
print("Comparison Before:", cb)
print("Comparison After:", ca)
print("Programme Change:", programme_change)
print("Comparison Change:", comparison_change)
print("DiD Effect:", did_effect)
print("DiD Percentage:", did_percentage)

four_means.to_csv(
    "outputs/did_four_means.csv"
)

pd.DataFrame({
    "measure": [
        "Programme Change",
        "Comparison Change",
        "DiD Effect",
        "DiD Percentage"
    ],
    "value": [
        programme_change,
        comparison_change,
        did_effect,
        did_percentage
    ]
}).to_csv(
    "outputs/did_results.csv",
    index=False
)

# ============================================================
# STEP 11: SAVE INITIAL RESULTS
# ============================================================

print("\nSTEP 11: INITIAL RESULTS SAVED")

print("outputs/did_four_means.csv")
print("outputs/did_results.csv")

# ============================================================
# STEP 12: PLACEBO TEST
# ============================================================

print("\nSTEP 12: PLACEBO TEST")

placebo_date = pd.Timestamp("2025-09-02")

data["placebo_period"] = np.where(
    data["week_start"] >= placebo_date,
    "After",
    "Before"
)

placebo_means = data.pivot_table(
    index="programme_group",
    columns="placebo_period",
    values="kwh_per_connection_week",
    aggfunc="mean"
)

print("\nPlacebo Means:")
print(placebo_means)

ppb = placebo_means.loc["Programme", "Before"]
ppa = placebo_means.loc["Programme", "After"]

pcb = placebo_means.loc["Comparison", "Before"]
pca = placebo_means.loc["Comparison", "After"]

placebo_effect = (ppa - ppb) - (pca - pcb)

print("\nPlacebo DiD Effect:", placebo_effect)

placebo_means.to_csv(
    "outputs/placebo_means.csv"
)

# ============================================================
# STEP 13: OUTPUT FILES
# ============================================================

print("\nSTEP 13: OUTPUT FILES")

for filename in os.listdir("outputs"):
    print(filename)

# ============================================================
# STEP 14: SPECIAL VILLAGE CHECKS
# ============================================================

print("\nSTEP 14: SPECIAL VILLAGE CHECKS")

late_start_ids = [
    "V-03", "V-14", "V-28", "V-38"
]

print("\nLate Start Villages:")

print(
    data[data["village_id"].isin(late_start_ids)]
    .groupby("village_id")["week_start"]
    .agg(["min", "max"])
)

print("\nV-04 and V-11 Billing Records:")

print(
    data[data["village_id"].isin(["V-04", "V-11"])]
    .groupby("village_id")["kwh_sold"]
    .agg(["count", "sum", "mean"])
)

print("\nSpillover Villages:")

spillover_ids = ["V-29", "V-37", "V-39"]

print(
    villages[
        villages["village_id"].isin(spillover_ids)
    ][["village_id", "application_status"]]
)

print("\nWaitlisted Villages:")

print(
    villages[
        villages["application_status"] == "waitlisted"
    ]
)

# ============================================================
# STEP 15: ACTUAL PROGRAMME START DATES
# ============================================================

print("\nSTEP 15: ACTUAL PROGRAMME START DATES")

data["actual_start_date"] = pd.NaT

data.loc[
    data["application_status"] == "programme",
    "actual_start_date"
] = pd.Timestamp("2026-03-02")

data.loc[
    data["village_id"].isin(late_start_ids),
    "actual_start_date"
] = pd.Timestamp("2026-05-04")

data["treated_after"] = (
    (data["application_status"] == "programme")
    & (data["week_start"] >= data["actual_start_date"])
)

print("\nProgramme Start Dates:")

print(
    data[
        data["application_status"] == "programme"
    ][["village_id", "actual_start_date"]]
    .drop_duplicates()
    .sort_values("village_id")
    .to_string(index=False)
)

print("\nTreatment Counts:")
print(data["treated_after"].value_counts())

data.to_csv(
    "outputs/data_with_actual_treatment_dates.csv",
    index=False
)

# ============================================================
# STEP 16: TWO-WAY FIXED EFFECTS MODEL
# ============================================================

print("\nSTEP 16: TWO-WAY FIXED EFFECTS MODEL")

model_data = data.dropna(
    subset=[
        "kwh_per_connection_week",
        "village_id",
        "week_start"
    ]
).copy()

model_data["treated_after"] = (
    model_data["treated_after"].astype(int)
)

twfe_model = smf.ols(
    "kwh_per_connection_week ~ treated_after "
    "+ C(village_id) + C(week_start)",
    data=model_data
).fit(
    cov_type="cluster",
    cov_kwds={"groups": model_data["village_id"]}
)

effect = twfe_model.params["treated_after"]
std_error = twfe_model.bse["treated_after"]
p_value = twfe_model.pvalues["treated_after"]
ci = twfe_model.conf_int().loc["treated_after"]

print("\nTWFE RESULTS")
print("Treatment Effect:", effect)
print("Standard Error:", std_error)
print("P-value:", p_value)
print("95% CI:", ci.iloc[0], "to", ci.iloc[1])
print("R-squared:", twfe_model.rsquared)

pd.DataFrame({
    "measure": [
        "Treatment Effect",
        "Standard Error",
        "P-value",
        "95% CI Lower",
        "95% CI Upper",
        "R-squared"
    ],
    "value": [
        effect,
        std_error,
        p_value,
        ci.iloc[0],
        ci.iloc[1],
        twfe_model.rsquared
    ]
}).to_csv(
    "outputs/twfe_results.csv",
    index=False
)

# ============================================================
# STEP 17: EVENT STUDY ANALYSIS
# ============================================================

print("\nSTEP 17: EVENT STUDY ANALYSIS")

event_data = data.dropna(
    subset=[
        "kwh_per_connection_week",
        "week_start",
        "village_id"
    ]
).copy()

# Keep comparison villages in the data.
# Only programme villages receive an event week.

event_data["event_week"] = np.nan

treated_mask = (
    event_data["application_status"] == "programme"
)

event_data.loc[treated_mask, "event_week"] = (
    (
        event_data.loc[treated_mask, "week_start"]
        -
        event_data.loc[treated_mask, "actual_start_date"]
    ).dt.days // 7
)

event_terms = []
event_columns = {}

# Week -1 is the reference period.
for week in range(-12, 13):

    if week == -1:
        continue

    if week < 0:
        column = f"event_m{abs(week)}"
    else:
        column = f"event_p{week}"

    event_data[column] = (
        event_data["event_week"] == week
    ).astype(int)

    event_terms.append(column)
    event_columns[column] = week

formula = (
    "kwh_per_connection_week ~ "
    + " + ".join(event_terms)
    + " + C(village_id) + C(week_start)"
)

print("\nEvent Study Formula:")
print(formula)

event_model = smf.ols(
    formula=formula,
    data=event_data
).fit(
    cov_type="cluster",
    cov_kwds={"groups": event_data["village_id"]}
)

results = []

for column, week in event_columns.items():

    confidence = event_model.conf_int().loc[column]

    results.append({
        "event_week": week,
        "effect": event_model.params[column],
        "standard_error": event_model.bse[column],
        "p_value": event_model.pvalues[column],
        "lower_ci": confidence.iloc[0],
        "upper_ci": confidence.iloc[1]
    })

# Reference week -1 equals zero.
results.append({
    "event_week": -1,
    "effect": 0.0,
    "standard_error": np.nan,
    "p_value": np.nan,
    "lower_ci": 0.0,
    "upper_ci": 0.0
})

event_results = pd.DataFrame(results)

event_results = event_results.sort_values(
    "event_week"
).reset_index(drop=True)

print("\nEVENT STUDY RESULTS")
print(event_results.to_string(index=False))

event_results.to_csv(
    "outputs/event_study_results.csv",
    index=False
)

plt.figure(figsize=(12, 6))

plt.errorbar(
    event_results["event_week"],
    event_results["effect"],
    yerr=[
        event_results["effect"] - event_results["lower_ci"],
        event_results["upper_ci"] - event_results["effect"]
    ],
    fmt="o-",
    capsize=4
)

plt.axhline(0, linestyle="--")
plt.axvline(-0.5, linestyle=":", color="gray")

plt.title("Event Study: Electricity Usage Around Programme Start")
plt.xlabel("Weeks Relative to Actual Programme Start")
plt.ylabel("Estimated Effect (kWh per Connection per Week)")
plt.grid(True)
plt.tight_layout()

plt.savefig(
    "outputs/event_study_plot.png"
)

plt.close()

print("\nEvent study results saved!")
print("Event study chart saved!")

# ============================================================
# FINAL COMPLETION
# ============================================================

print("\n" + "=" * 65)
print("ALL 17 STEPS COMPLETED SUCCESSFULLY!")
print("=" * 65)

print("\nGenerated output files:")

for filename in sorted(os.listdir("outputs")):
    print("-", filename)

# ============================================================
# STEP 18: ROBUSTNESS CHECK - EXCLUDE SPILLOVER VILLAGES
# ============================================================

print("\nSTEP 18: EXCLUDE SPILLOVER VILLAGES")

spillover_ids = ["V-29", "V-37", "V-39"]

robust_data = data[
    ~data["village_id"].isin(spillover_ids)
].copy()

robust_data = robust_data.dropna(
    subset=[
        "kwh_per_connection_week",
        "village_id",
        "week_start"
    ]
).copy()

robust_data["treated_after"] = (
    robust_data["treated_after"].astype(int)
)

print("Excluded Villages:", spillover_ids)
print("Remaining Villages:", robust_data["village_id"].nunique())
print("Remaining Records:", len(robust_data))

robust_model = smf.ols(
    "kwh_per_connection_week ~ treated_after "
    "+ C(village_id) + C(week_start)",
    data=robust_data
).fit(
    cov_type="cluster",
    cov_kwds={"groups": robust_data["village_id"]}
)

robust_effect = robust_model.params["treated_after"]
robust_se = robust_model.bse["treated_after"]
robust_p = robust_model.pvalues["treated_after"]
robust_ci = robust_model.conf_int().loc["treated_after"]

print("\nROBUSTNESS RESULTS")

print("Treatment Effect:", robust_effect)
print("Standard Error:", robust_se)
print("P-value:", robust_p)

print(
    "95% Confidence Interval:",
    robust_ci.iloc[0],
    "to",
    robust_ci.iloc[1]
)

robust_results = pd.DataFrame({
    "measure": [
        "Treatment Effect",
        "Standard Error",
        "P-value",
        "95% CI Lower",
        "95% CI Upper"
    ],
    "value": [
        robust_effect,
        robust_se,
        robust_p,
        robust_ci.iloc[0],
        robust_ci.iloc[1]
    ]
})

robust_results.to_csv(
    "outputs/spillover_robustness.csv",
    index=False
)

print("\nResults saved: outputs/spillover_robustness.csv")
print("STEP 18 COMPLETED!")
# ============================================================
# STEP 19: WAITLIST VILLAGES COMPARISON
# ============================================================

print("\nSTEP 19: WAITLIST VILLAGES COMPARISON")

# Keep only programme and waitlisted villages
waitlist_data = data[
    data["application_status"].isin(["programme", "waitlisted"])
].copy()

# Remove rows with missing usage
waitlist_data = waitlist_data.dropna(
    subset=["kwh_per_connection_week", "village_id", "week_start"]
).copy()

# Treatment variable
waitlist_data["treated_after"] = (
    waitlist_data["treated_after"].astype(int)
)

print("Villages Included:",
      waitlist_data["village_id"].nunique())

print("Records Included:", len(waitlist_data))

print("\nVillage Groups:")
print(waitlist_data.groupby("application_status")["village_id"].nunique())

# Two-way fixed effects model
waitlist_model = smf.ols(
    "kwh_per_connection_week ~ treated_after "
    "+ C(village_id) + C(week_start)",
    data=waitlist_data
).fit(
    cov_type="cluster",
    cov_kwds={"groups": waitlist_data["village_id"]}
)

# Results
waitlist_effect = waitlist_model.params["treated_after"]
waitlist_se = waitlist_model.bse["treated_after"]
waitlist_p = waitlist_model.pvalues["treated_after"]
waitlist_ci = waitlist_model.conf_int().loc["treated_after"]

print("\nWAITLIST COMPARISON RESULTS")

print("Treatment Effect:", waitlist_effect)
print("Standard Error:", waitlist_se)
print("P-value:", waitlist_p)

print(
    "95% Confidence Interval:",
    waitlist_ci.iloc[0],
    "to",
    waitlist_ci.iloc[1]
)

# Save results
waitlist_results = pd.DataFrame({
    "measure": [
        "Treatment Effect",
        "Standard Error",
        "P-value",
        "95% CI Lower",
        "95% CI Upper"
    ],
    "value": [
        waitlist_effect,
        waitlist_se,
        waitlist_p,
        waitlist_ci.iloc[0],
        waitlist_ci.iloc[1]
    ]
})

waitlist_results.to_csv(
    "outputs/waitlist_comparison.csv",
    index=False
)

print("\nResults saved: outputs/waitlist_comparison.csv")
print("STEP 19 COMPLETED!")
# ============================================================
# STEP 20: PERMUTATION TEST (300 ITERATIONS)
# ============================================================

print("\nSTEP 20: PERMUTATION TEST")

import numpy as np

# Prepare data
perm_data = data.dropna(
    subset=["kwh_per_connection_week", "village_id", "week_start"]
).copy()

perm_data["week_start"] = pd.to_datetime(
    perm_data["week_start"]
)

# Common programme date for this permutation comparison
perm_data["after"] = (
    perm_data["week_start"] >= pd.Timestamp("2026-03-02")
).astype(int)

# Actual programme village IDs
all_villages = perm_data["village_id"].unique()

actual_programme_ids = set(
    perm_data.loc[
        perm_data["application_status"] == "programme",
        "village_id"
    ].unique()
)

number_programme = len(actual_programme_ids)

def calculate_did(df, programme_ids):

    temp = df.copy()

    temp["group"] = temp["village_id"].isin(
        programme_ids
    ).astype(int)

    means = temp.groupby(
        ["group", "after"]
    )["kwh_per_connection_week"].mean()

    return (
        (means.loc[1, 1] - means.loc[1, 0])
        -
        (means.loc[0, 1] - means.loc[0, 0])
    )

# Observed effect
observed_effect = calculate_did(
    perm_data,
    actual_programme_ids
)

print("Observed DiD Effect:", observed_effect)
print("Programme Villages:", number_programme)

# Run 300 permutations
np.random.seed(42)

permutation_effects = []

for i in range(300):

    random_programme_ids = set(
        np.random.choice(
            all_villages,
            size=number_programme,
            replace=False
        )
    )

    random_effect = calculate_did(
        perm_data,
        random_programme_ids
    )

    permutation_effects.append(random_effect)

# Calculate permutation p-value
permutation_effects = np.array(permutation_effects)

permutation_p_value = (
    np.sum(
        np.abs(permutation_effects)
        >= abs(observed_effect)
    ) + 1
) / (len(permutation_effects) + 1)

print("\nPERMUTATION TEST RESULTS")

print("Iterations:", len(permutation_effects))
print("Observed Effect:", observed_effect)
print("Average Random Effect:", np.mean(permutation_effects))
print("Permutation P-value:", permutation_p_value)

print(
    "Random Effect 2.5%:",
    np.percentile(permutation_effects, 2.5)
)

print(
    "Random Effect 97.5%:",
    np.percentile(permutation_effects, 97.5)
)

# Save results
permutation_results = pd.DataFrame({
    "iteration": range(1, 301),
    "random_effect": permutation_effects
})

permutation_results.to_csv(
    "outputs/permutation_test_results.csv",
    index=False
)

summary = pd.DataFrame({
    "measure": [
        "Observed Effect",
        "Average Random Effect",
        "Permutation P-value",
        "Random Effect 2.5%",
        "Random Effect 97.5%"
    ],
    "value": [
        observed_effect,
        np.mean(permutation_effects),
        permutation_p_value,
        np.percentile(permutation_effects, 2.5),
        np.percentile(permutation_effects, 97.5)
    ]
})

summary.to_csv(
    "outputs/permutation_test_summary.csv",
    index=False
)

print("\nResults saved successfully!")
print("STEP 20 COMPLETED!")
# ============================================================
# STEP 21: COMBINE V-04 AND V-11 BILLING UNIT
# ============================================================

print("\nSTEP 21: COMBINE V-04 AND V-11 BILLING UNIT")

billing_data = data.copy()

billing_data["week_start"] = pd.to_datetime(
    billing_data["week_start"]
)

# From 5 January 2026, V-11 joins V-04
billing_data["billing_unit_id"] = billing_data["village_id"]

billing_data.loc[
    (billing_data["village_id"] == "V-11") &
    (billing_data["week_start"] >= pd.Timestamp("2026-01-05")),
    "billing_unit_id"
] = "V-04"

# Aggregate records by billing unit and week
combined_data = billing_data.groupby(
    ["billing_unit_id", "week_start"],
    as_index=False
).agg({
    "kwh_sold": "sum",
    "active_connections": "sum",
    "metering_days": "max"
})

# Recalculate weekly usage per connection
combined_data["kwh_per_connection_week"] = (
    combined_data["kwh_sold"] * 7
    /
    (
        combined_data["active_connections"]
        * combined_data["metering_days"]
    )
)

combined_data.loc[
    (combined_data["active_connections"] <= 0) |
    (combined_data["metering_days"] <= 0),
    "kwh_per_connection_week"
] = np.nan

print("\nCombined V-04 Billing Records:")

print(
    combined_data[
        combined_data["billing_unit_id"] == "V-04"
    ].tail(10)
)

print("\nTotal Billing Units:",
      combined_data["billing_unit_id"].nunique())

print("\nCombined data shape:", combined_data.shape)

combined_data.to_csv(
    "outputs/combined_billing_data.csv",
    index=False
)

print("\nSaved: outputs/combined_billing_data.csv")
print("STEP 21 COMPLETED!")
# ============================================================
# STEP 22: VILLAGE LEVEL WEEKLY ELECTRICITY ANALYSIS
# ============================================================

print("\nSTEP 22: VILLAGE LEVEL WEEKLY ELECTRICITY")

village_weekly = combined_data.copy()

village_weekly["kwh_per_village_week"] = (
    village_weekly["kwh_sold"] * 7
    / village_weekly["metering_days"]
)

print("\nAverage kWh per Village per Week:")

print(
    village_weekly[
        "kwh_per_village_week"
    ].mean()
)

print("\nVillage Weekly Summary:")

print(
    village_weekly[
        "kwh_per_village_week"
    ].describe()
)

village_weekly.to_csv(
    "outputs/village_weekly_electricity.csv",
    index=False
)

print("\nSaved: outputs/village_weekly_electricity.csv")
print("STEP 22 COMPLETED!")
# STEP 23: CHECK UNUSUALLY HIGH ELECTRICITY RECORDS

print("\nSTEP 23: HIGH ELECTRICITY RECORD CHECK")

high_usage = village_weekly.sort_values(
    by="kwh_per_village_week",
    ascending=False
).head(10)

print("\nTop 10 Highest Electricity Records:")
print(
    high_usage[
        [
            "billing_unit_id",
            "week_start",
            "metering_days",
            "kwh_sold",
            "kwh_per_village_week"
        ]
    ].to_string(index=False)
)

print("\nSTEP 23 COMPLETED!")
# STEP 24: VERIFY V-19 HIGH ELECTRICITY RECORD

print("\nSTEP 24: VERIFY V-19 RECORD")

v19_check = combined_data[
    (combined_data["billing_unit_id"] == "V-19") &
    (combined_data["week_start"].astype(str).str.startswith("2026-07-13"))
]

print(v19_check.to_string(index=False))

print("\nV-19 Weekly Electricity Around July 2026:")

v19_trend = combined_data[
    (combined_data["billing_unit_id"] == "V-19") &
    (combined_data["week_start"].astype(str).str.startswith("2026-07"))
]

print(v19_trend.to_string(index=False))

print("\nSTEP 24 COMPLETED!")
# STEP 25: OUTLIER SENSITIVITY DATASET

print("\nSTEP 25: OUTLIER SENSITIVITY CHECK")

sensitivity_data = village_weekly.copy()

outlier_mask = (
    (sensitivity_data["billing_unit_id"] == "V-19") &
    (sensitivity_data["week_start"].astype(str).str.startswith("2026-07-13"))
)

print("Outlier records found:", outlier_mask.sum())

sensitivity_data = sensitivity_data.loc[~outlier_mask].copy()

print("Original records:", len(village_weekly))
print("Records after exclusion:", len(sensitivity_data))

print(
    "Average kWh per Village per Week:",
    sensitivity_data["kwh_per_village_week"].mean()
)

sensitivity_data.to_csv(
    "outputs/village_weekly_electricity_sensitivity.csv",
    index=False
)

print("Sensitivity dataset saved successfully!")
print("STEP 25 COMPLETED!")
# STEP 26: VILLAGE LEVEL DIFFERENCE-IN-DIFFERENCES

print("\nSTEP 26: VILLAGE LEVEL DID MODEL")

import statsmodels.formula.api as smf

village_did = sensitivity_data.copy()

village_did["week_start"] = pd.to_datetime(
    village_did["week_start"]
)

# Merge programme information
village_did = village_did.merge(
    villages[["village_id", "application_status"]],
    left_on="billing_unit_id",
    right_on="village_id",
    how="left"
)

# Programme group
village_did["programme"] = (
    village_did["application_status"] == "programme"
).astype(int)

# Common programme start date
village_did["post"] = (
    village_did["week_start"] >= pd.Timestamp("2026-03-02")
).astype(int)

village_did["did"] = (
    village_did["programme"] * village_did["post"]
)

# Remove missing values
village_did = village_did.dropna(
    subset=["kwh_per_village_week"]
)

# Two-way fixed effects
model = smf.ols(
    "kwh_per_village_week ~ did + C(billing_unit_id) + C(week_start)",
    data=village_did
).fit(
    cov_type="cluster",
    cov_kwds={"groups": village_did["billing_unit_id"]}
)

print("\nVILLAGE LEVEL DID RESULTS")
print("Treatment Effect:", model.params["did"])
print("Standard Error:", model.bse["did"])
print("P-value:", model.pvalues["did"])
print("95% Confidence Interval:")
print(model.conf_int().loc["did"])

results = pd.DataFrame({
    "treatment_effect": [model.params["did"]],
    "standard_error": [model.bse["did"]],
    "p_value": [model.pvalues["did"]],
    "lower_ci": [model.conf_int().loc["did", 0]],
    "upper_ci": [model.conf_int().loc["did", 1]]
})

results.to_csv(
    "outputs/village_level_did_results.csv",
    index=False
)

print("\nSaved: outputs/village_level_did_results.csv")
print("STEP 26 COMPLETED!")
# STEP 27: VILLAGE LEVEL DID WITH ACTUAL START DATES

print("\nSTEP 27: ACTUAL START DATE DID MODEL")

import pandas as pd
import statsmodels.formula.api as smf

actual_did = sensitivity_data.copy()

actual_did["week_start"] = pd.to_datetime(
    actual_did["week_start"]
)

# Village information merge
actual_did = actual_did.merge(
    villages[["village_id", "application_status"]],
    left_on="billing_unit_id",
    right_on="village_id",
    how="left"
)

# Actual programme start dates
start_dates = {
    "V-01": "2026-03-02",
    "V-03": "2026-05-04",
    "V-05": "2026-03-02",
    "V-06": "2026-03-02",
    "V-08": "2026-03-02",
    "V-14": "2026-05-04",
    "V-19": "2026-03-02",
    "V-21": "2026-03-02",
    "V-23": "2026-03-02",
    "V-24": "2026-03-02",
    "V-28": "2026-05-04",
    "V-30": "2026-03-02",
    "V-32": "2026-03-02",
    "V-35": "2026-03-02",
    "V-36": "2026-03-02",
    "V-38": "2026-05-04",
    "V-55": "2026-03-02",
    "V-56": "2026-03-02"
}

actual_did["actual_start_date"] = (
    actual_did["billing_unit_id"].map(start_dates)
)

actual_did["actual_start_date"] = pd.to_datetime(
    actual_did["actual_start_date"]
)

# Treatment becomes active on actual start date
actual_did["treated_after"] = (
    (actual_did["application_status"] == "programme") &
    (actual_did["week_start"] >= actual_did["actual_start_date"])
).astype(int)

actual_did = actual_did.dropna(
    subset=["kwh_per_village_week"]
)

# Two-way fixed effects model
model_actual = smf.ols(
    "kwh_per_village_week ~ treated_after + "
    "C(billing_unit_id) + C(week_start)",
    data=actual_did
).fit(
    cov_type="cluster",
    cov_kwds={"groups": actual_did["billing_unit_id"]}
)

print("\nACTUAL START DATE DID RESULTS")
print("Treatment Effect:", model_actual.params["treated_after"])
print("Standard Error:", model_actual.bse["treated_after"])
print("P-value:", model_actual.pvalues["treated_after"])
print("95% Confidence Interval:")
print(model_actual.conf_int().loc["treated_after"])

results_actual = pd.DataFrame({
    "treatment_effect": [model_actual.params["treated_after"]],
    "standard_error": [model_actual.bse["treated_after"]],
    "p_value": [model_actual.pvalues["treated_after"]],
    "lower_ci": [model_actual.conf_int().loc["treated_after", 0]],
    "upper_ci": [model_actual.conf_int().loc["treated_after", 1]]
})

results_actual.to_csv(
    "outputs/actual_start_date_did_results.csv",
    index=False
)

print("\nSaved: outputs/actual_start_date_did_results.csv")
print("STEP 27 COMPLETED!")
# STEP 28: FINANCIAL IMPACT CALCULATION

print("\nSTEP 28: FINANCIAL IMPACT")

# Actual start date treatment effect
extra_kwh = model_actual.params["treated_after"]

# Financial assumptions from programme brief
tariff_per_kwh = 18
company_margin_per_kwh = 8
customer_earnings_per_kwh = 48

# Weekly impact per village
weekly_company_margin = extra_kwh * company_margin_per_kwh
weekly_customer_earnings = extra_kwh * customer_earnings_per_kwh
weekly_customer_bill = extra_kwh * tariff_per_kwh

financial_results = pd.DataFrame({
    "measure": [
        "Estimated Extra Electricity (kWh/village/week)",
        "Company Net Margin (Rs/village/week)",
        "Customer Gross Extra Earnings (Rs/village/week)",
        "Customer Electricity Bill (Rs/village/week)"
    ],
    "value": [
        extra_kwh,
        weekly_company_margin,
        weekly_customer_earnings,
        weekly_customer_bill
    ]
})

print("\nFINANCIAL IMPACT RESULTS")
print(financial_results.to_string(index=False))

financial_results.to_csv(
    "outputs/financial_impact_results.csv",
    index=False
)

print("\nSaved: outputs/financial_impact_results.csv")
print("STEP 28 COMPLETED!")
# STEP 29: PERCENTAGE AND TOTAL PROGRAMME IMPACT

print("\nSTEP 29: PERCENTAGE AND TOTAL PROGRAMME IMPACT")

# Average pre-programme electricity usage
treated_pre = actual_did[
    (actual_did["application_status"] == "programme") &
    (actual_did["treated_after"] == 0)
]

baseline_kwh = treated_pre["kwh_per_village_week"].mean()

# Percentage impact
effect_kwh = model_actual.params["treated_after"]
percentage_impact = (effect_kwh / baseline_kwh) * 100

# Total programme villages
programme_villages = 18

# Weekly impact for all programme villages
total_extra_kwh = effect_kwh * programme_villages
total_company_margin = total_extra_kwh * 8
total_customer_earnings = total_extra_kwh * 48
total_customer_bill = total_extra_kwh * 18

print("\nBASELINE ELECTRICITY:")
print("Average Pre-Programme Usage:", baseline_kwh)

print("\nPERCENTAGE IMPACT:")
print("Estimated Increase (%):", percentage_impact)

print("\nTOTAL WEEKLY PROGRAMME IMPACT:")
print("Extra Electricity:", total_extra_kwh, "kWh")
print("Company Net Margin: Rs.", total_company_margin)
print("Customer Gross Extra Earnings: Rs.", total_customer_earnings)
print("Customer Electricity Bill: Rs.", total_customer_bill)

step29_results = pd.DataFrame({
    "measure": [
        "Pre-Programme Baseline kWh",
        "Estimated Increase Percentage",
        "Total Extra Electricity kWh per Week",
        "Total Company Margin Rs per Week",
        "Total Customer Gross Earnings Rs per Week",
        "Total Customer Bill Rs per Week"
    ],
    "value": [
        baseline_kwh,
        percentage_impact,
        total_extra_kwh,
        total_company_margin,
        total_customer_earnings,
        total_customer_bill
    ]
})

step29_results.to_csv(
    "outputs/percentage_programme_impact.csv",
    index=False
)

print("\nSaved: outputs/percentage_programme_impact.csv")
print("STEP 29 COMPLETED!")
# STEP 30: VILLAGE LEVEL PLACEBO TEST

print("\nSTEP 30: VILLAGE LEVEL PLACEBO TEST")

# Use only data before the real programme began
placebo_data = actual_did[
    actual_did["week_start"] < pd.Timestamp("2026-03-02")
].copy()

# Fake programme start date
fake_start_date = pd.Timestamp("2025-09-02")

placebo_data["placebo_treated"] = (
    (placebo_data["application_status"] == "programme") &
    (placebo_data["week_start"] >= fake_start_date)
).astype(int)

# Placebo fixed effects model
placebo_model = smf.ols(
    "kwh_per_village_week ~ placebo_treated + "
    "C(billing_unit_id) + C(week_start)",
    data=placebo_data
).fit(
    cov_type="cluster",
    cov_kwds={"groups": placebo_data["billing_unit_id"]}
)

print("\nVILLAGE LEVEL PLACEBO RESULTS")
print("Fake Start Date:", fake_start_date.date())
print("Placebo Effect:", placebo_model.params["placebo_treated"])
print("Standard Error:", placebo_model.bse["placebo_treated"])
print("P-value:", placebo_model.pvalues["placebo_treated"])
print("95% Confidence Interval:")
print(placebo_model.conf_int().loc["placebo_treated"])

placebo_results = pd.DataFrame({
    "placebo_effect": [placebo_model.params["placebo_treated"]],
    "standard_error": [placebo_model.bse["placebo_treated"]],
    "p_value": [placebo_model.pvalues["placebo_treated"]],
    "lower_ci": [placebo_model.conf_int().loc["placebo_treated", 0]],
    "upper_ci": [placebo_model.conf_int().loc["placebo_treated", 1]]
})

placebo_results.to_csv(
    "outputs/village_level_placebo_results.csv",
    index=False
)

print("\nSaved: outputs/village_level_placebo_results.csv")
print("STEP 30 COMPLETED!")
# STEP 31: FINAL DIAGNOSTIC SUMMARY

print("\nSTEP 31: FINAL DIAGNOSTIC SUMMARY")

diagnostics = pd.DataFrame({
    "Diagnostic": [
        "Actual Programme Effect",
        "Actual Programme P-value",
        "Actual Programme 95% CI Lower",
        "Actual Programme 95% CI Upper",
        "Placebo Effect",
        "Placebo P-value",
        "Percentage Impact",
        "Pre-Programme Baseline",
        "Parallel Trends Warning"
    ],
    "Result": [
        model_actual.params["treated_after"],
        model_actual.pvalues["treated_after"],
        model_actual.conf_int().loc["treated_after", 0],
        model_actual.conf_int().loc["treated_after", 1],
        placebo_model.params["placebo_treated"],
        placebo_model.pvalues["placebo_treated"],
        percentage_impact,
        baseline_kwh,
        "Pre-trends may not be parallel"
    ]
})

print("\nFINAL DIAGNOSTIC TABLE")
print(diagnostics.to_string(index=False))

diagnostics.to_csv(
    "outputs/final_diagnostic_summary.csv",
    index=False
)

print("\nSaved: outputs/final_diagnostic_summary.csv")
print("STEP 31 COMPLETED!")