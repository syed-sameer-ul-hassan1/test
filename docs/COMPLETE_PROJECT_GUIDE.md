# Complete Project Guide: Smart Patient Triage

This document explains every file, class, method, scoring rule, UI page, test, and data schema in the `Smart_Patient_Triage` repository.

## Project Overview

Smart Patient Triage and Health Risk Assessment Dashboard is a Python and Streamlit university semester prototype. It accepts fictional patient details, vital signs, and reported symptoms, evaluates them with deterministic rules to assign a `Low`, `Moderate`, or `High` demonstration priority, writes records to CSV files, and renders descriptive statistics and charts.

This codebase is strictly an educational prototype. It has these boundaries:

* It is not a medical device and does not produce clinical diagnoses.
* It does not suggest medications, dosages, or treatments.
* It uses manually configured rules rather than machine learning.
* A `Low` result never guarantees a person is medically safe.
* Emergency warning symptoms and extreme vital sign inputs trigger a prominent emergency notice directing the user to seek immediate professional care.
* Only fictional patient information should be entered or stored in `data/patients.csv` and `data/assessments.csv`.

## Repository Structure

```text
Smart_Patient_Triage/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   └── config.toml
├── modules/
│   ├── __init__.py
│   ├── patient.py
│   ├── assessment.py
│   ├── risk_analyzer.py
│   ├── patient_manager.py
│   └── data_analysis.py
├── pages/
│   ├── dashboard.py
│   ├── registration.py
│   ├── assessment.py
│   ├── records.py
│   ├── analytics.py
│   └── about.py
├── data/
│   ├── patients.csv
│   └── assessments.csv
├── tests/
│   └── test_triage.py
├── docs/
│   ├── VIVA_GUIDE.md
│   ├── TEST_CASES.md
│   └── COMPLETE_PROJECT_GUIDE.md
├── reports/
│   └── Smart_Patient_Triage_Report.pdf
├── assets/
└── .venv/
```

## System Architecture and Data Flow

The project follows a three layer structure:

1. UI layer (`app.py`, `pages/*.py`, `.streamlit/config.toml`): handles navigation, styling, input forms, tables, charts, and CSV downloads.
2. Application logic and data layer (`modules/*.py`): defines domain models (`Patient`, `Assessment`), the rule engine (`RiskAnalyzer`), CSV persistence (`PatientManager`), and analytics/chart builders (`DataAnalysis`).
3. Storage layer (`data/patients.csv`, `data/assessments.csv`): stores persistent records as plain UTF-8 CSV files.

```mermaid
flowchart TD
    App["app.py (Navigation and CSS)"]
    P1["pages/dashboard.py"]
    P2["pages/registration.py"]
    P3["pages/assessment.py"]
    P4["pages/records.py"]
    P5["pages/analytics.py"]
    P6["pages/about.py"]

    PM["modules/patient_manager.py (PatientManager)"]
    RA["modules/risk_analyzer.py (RiskAnalyzer)"]
    DA["modules/data_analysis.py (DataAnalysis)"]
    Pat["modules/patient.py (Patient)"]
    Asm["modules/assessment.py (Assessment)"]

    CSV1["data/patients.csv"]
    CSV2["data/assessments.csv"]

    App --> P1
    App --> P2
    App --> P3
    App --> P4
    App --> P5
    App --> P6

    P1 --> PM
    P1 --> DA
    P2 --> PM
    P2 --> Pat
    P3 --> PM
    P3 --> RA
    P4 --> PM
    P4 --> Pat
    P5 --> DA
    P6 --> RA

    RA --> Asm
    PM --> Pat
    PM --> Asm
    DA --> PM

    PM --> CSV1
    PM --> CSV2
    DA --> CSV1
    DA --> CSV2
```

### Request Flow by Action

* Register a patient: `pages/registration.py` collects name, age, and gender, then calls `PatientManager.register_patient()`. That method generates the next `P` ID, constructs a validated `Patient`, appends it to the loaded list, and rewrites `data/patients.csv`.
* Run an assessment: `pages/assessment.py` loads registered patients, collects vital signs and symptoms, requests the next `A` ID, calls `RiskAnalyzer.assess()` to produce a validated `Assessment`, saves it through `PatientManager.save_assessment()`, and renders the result card with `RiskAnalyzer.get_priority_guidance()`.
* View or edit records: `pages/records.py` filters patients with `PatientManager.search_patients()`, shows descending history via `PatientManager.get_patient_history()`, exports history as CSV bytes, and saves edits via `PatientManager.update_patient()`.
* Inspect dashboard and analytics: `pages/dashboard.py` and `pages/analytics.py` call `DataAnalysis`, which reads both CSV files into Pandas DataFrames, joins them on `patient_id`, computes NumPy means and population standard deviations, and builds Matplotlib/Seaborn figures.

## File by File Reference

### Entry Point and Configuration

#### `app.py`

Streamlit application entry point executed via `streamlit run app.py`.

* Defines `CUSTOM_CSS`, injected once per run with `st.markdown(..., unsafe_allow_html=True)`. It styles:
  * Layout container (`.main .block-container`, max width `1180px`)
  * Page header (`.triage-header`)
  * Information banner (`.disclaimer-banner`)
  * Dashboard cards (`.kpi-card`, `.kpi-label`, `.kpi-value`, `.kpi-value-low`, `.kpi-value-moderate`, `.kpi-value-high`, `.kpi-sub`)
  * Priority badges (`.priority-pill`, `.pill-low`, `.pill-moderate`, `.pill-high`)
  * Assessment card (`.result-card`)
  * Emergency warning banner (`.emergency-box`)
  * Sidebar educational disclaimer (`.sidebar-note`)
  * Monospace numeric display (`.mono-value`)
* Defines `main()` and invokes it at module level:
  * Calls `st.set_page_config(page_title="Smart Patient Triage", layout="wide", initial_sidebar_state="expanded")`.
  * Injects `CUSTOM_CSS`.
  * Declares six ordered `st.Page` entries and registers them via `st.navigation(pages)` so sidebar labels are clean titles instead of filenames:
    1. `pages/dashboard.py` as `Dashboard` (`default=True`)
    2. `pages/registration.py` as `Patient Registration`
    3. `pages/assessment.py` as `New Assessment`
    4. `pages/records.py` as `Patient Records`
    5. `pages/analytics.py` as `Analytics`
    6. `pages/about.py` as `About the Project`
  * Renders the shared sidebar title, caption, and educational notice box.
  * Executes `navigation.run()` to render the active page.

#### `.streamlit/config.toml`

Configures the global Streamlit theme under `[theme]`:

| Key | Value | Role |
| --- | --- | --- |
| `primaryColor` | `#1B4D63` | Teal accent for buttons and active controls |
| `backgroundColor` | `#F4F7F9` | Main light slate canvas background |
| `secondaryBackgroundColor` | `#FFFFFF` | Cards, sidebar, and input surfaces |
| `textColor` | `#1E293B` | Dark slate body text |
| `font` | `sans serif` | Default UI font family |

#### `requirements.txt`

Lists the five external Python packages (unpinned versions):

| Package | Where Used |
| --- | --- |
| `streamlit` | `app.py` and all files in `pages/` |
| `pandas` | `modules/data_analysis.py`, `pages/dashboard.py`, `pages/registration.py`, `pages/records.py`, `pages/about.py` |
| `numpy` | `modules/data_analysis.py` (`np.mean`, `np.std`, `np.nan`) |
| `matplotlib` | `modules/data_analysis.py`, `pages/dashboard.py`, `pages/analytics.py`, `tests/test_triage.py` |
| `seaborn` | `modules/data_analysis.py` (theme, `histplot`, `scatterplot`, `despine`) |

Core domain and CSV modules (`patient.py`, `assessment.py`, `risk_analyzer.py`, `patient_manager.py`) use only the Python standard library (`datetime`, `copy`, `csv`, `pathlib`).

#### `.gitignore`

Prevents local environments, caches, secrets, and OS metadata from entering version control: `.venv/`, `venv/`, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.streamlit/secrets.toml`, `.DS_Store`, `Thumbs.db`.

---

### Core Modules (`modules/`)

#### `modules/__init__.py`

Empty package marker file (0 bytes) that marks `modules` as a Python package so imports like `from modules.patient import Patient` resolve cleanly.

#### `modules/patient.py`

Defines the `Patient` class representing one registered patient record.

Constants:
* `VALID_GENDERS = ("Female", "Male", "Other", "Prefer not to say")`

Instance attributes set in `__init__(patient_id, name, age, gender, created_at=None)`:
* `patient_id`: stripped non empty string (for example `P001`).
* `name`: stripped non empty string.
* `age`: integer from `0` to `120`. Booleans are explicitly rejected because `isinstance(True, int)` evaluates to `True` in Python.
* `gender`: matched case insensitively against `VALID_GENDERS` and stored using canonical capitalization.
* `created_at`: stripped non empty timestamp string; defaults to current time formatted as `"%Y-%m-%d %H:%M:%S"`.

Methods:

| Method | Behavior |
| --- | --- |
| `_validate_text(value, field_name)` | Checks `isinstance(value, str)` and non empty after `.strip()`; raises `ValueError` otherwise. |
| `_validate_age(age)` | Rejects `bool`, non `int`, `< 0`, or `> 120` with `ValueError`. |
| `_validate_gender(gender)` | Validates text and maps lowercase input to canonical entry in `VALID_GENDERS`; raises `ValueError` otherwise. |
| `update_details(name=None, age=None, gender=None)` | Atomic update: validates every provided field into local variables before mutating `self`, so a failing field leaves existing values untouched. |
| `get_details()` | Returns a dictionary matching `PatientManager.PATIENT_COLUMNS`. |
| `get_summary()` | Returns `"<id> \| <name> \| Age: <age> \| <gender>"`. |
| `from_dict(data)` (classmethod) | Ensures `patient_id`, `name`, `age`, and `gender` exist. Parses numeric string ages (such as CSV values) into `int`, then calls `cls(...)`. |
| `__str__()` | Delegates to `get_summary()`. |

#### `modules/assessment.py`

Defines the `Assessment` class representing one completed triage evaluation.

Constants:
* `VALID_PRIORITIES = ("Low", "Moderate", "High")`
* `LIST_SEPARATOR = "; "` (delimiter used when flattening list fields into CSV cells)

Instance attributes set in `__init__`:

| Attribute | Validation and Storage |
| --- | --- |
| `assessment_id` | Non empty stripped string (for example `A001`) |
| `patient_id` | Non empty stripped string |
| `temperature_c` | `int` or `float` (rejects `bool`), rounded to 1 decimal, range `30.0` to `45.0` |
| `systolic_bp` | `int` (rejects `bool`), range `50` to `300` |
| `diastolic_bp` | `int` (rejects `bool`), range `30` to `200`, must be strictly less than `systolic_bp` |
| `heart_rate` | `int` (rejects `bool`), range `20` to `250` |
| `symptoms` | Deduplicated list (case insensitive preservation of first casing) |
| `risk_score` | Non negative `int` (rejects `bool`) |
| `priority` | Normalized case insensitively to `VALID_PRIORITIES` |
| `reasons` | Deduplicated list of rule explanation strings |
| `emergency_alerts` | Deduplicated list of warning messages |
| `assessment_date` | Non empty stripped string; defaults to current `"%Y-%m-%d %H:%M:%S"` when `None` or blank |

Methods:

| Method | Behavior |
| --- | --- |
| `_validate_text(value, field_name)` | Requires non empty string; returns stripped text. |
| `_validate_temperature(value)` | Rejects `bool` and non numeric values; rounds to 1 decimal; checks `30.0` to `45.0`. |
| `_validate_int_range(value, field_name, minimum, maximum)` | Rejects `bool`, non `int`, and out of bounds values. |
| `_validate_non_negative_int(value, field_name)` | Rejects `bool`, non `int`, and negative values. |
| `_validate_priority(value)` | Maps case insensitively to `"Low"`, `"Moderate"`, or `"High"`. |
| `_normalize_list(items)` | Accepts `None`, `str` (split on `"; "`), `list`, or `tuple`. Skips non strings and blank entries; deduplicates case insensitively while preserving order. |
| `has_emergency_alert()` | Returns `True` when `emergency_alerts` is non empty. |
| `get_details()` | Returns a dictionary with shallow copies of list attributes. |
| `to_csv_dict()` | Returns a string dictionary matching CSV columns (`temperature_c` formatted to 1 decimal; lists joined with `"; "`). |
| `get_summary()` | Returns `"<id> \| Patient: <pid> \| Priority: <p> \| Score: <s> \| Emergency Alert: Yes/No"`. |
| `_parse_int(value, field_name)` (classmethod) | Converts `int` or integer strings (allowing leading minus) to `int`; rejects `bool` and invalid strings. |
| `_parse_float(value, field_name)` (classmethod) | Converts numeric values or strings via `float(...)`; rejects `bool`. |
| `from_dict(data)` (classmethod) | Checks all eight required keys (`assessment_id`, `patient_id`, `temperature_c`, `systolic_bp`, `diastolic_bp`, `heart_rate`, `risk_score`, `priority`), parses numbers, and constructs `Assessment`. |
| `__str__()` | Delegates to `get_summary()`. |

#### `modules/risk_analyzer.py`

Defines `RiskAnalyzer`, the deterministic weighted rule engine.

Class constants:
* `RULE_NOTICE`: text stating all rules are educational demonstration values and not clinical standards.
* `DEFAULT_RULES`: nested dictionary holding all thresholds, points, and symptom definitions. In `__init__(rules=None)`, `copy.deepcopy(self.DEFAULT_RULES)` is cloned into `self.rules` and recursively merged with optional `rules` overrides via `_merge_rules`. Custom overrides never mutate `DEFAULT_RULES`.

##### Complete Rule Breakdown (`DEFAULT_RULES`)

Priority thresholds:

| Total Score | Emergency Alert Present | Resulting Priority |
| --- | --- | --- |
| Any score | Yes | `High` (forced override) |
| `>= 6` | No | `High` |
| `3` to `5` | No | `Moderate` |
| `0` to `2` | No | `Low` |

Body temperature (`temperature_c`, evaluated top down):

| Condition | Points | Emergency Alert |
| --- | --- | --- |
| `< 35.0` C | `+3` | Yes (very low temperature) |
| `35.0` to `35.9` C (`< 36.0`) | `+1` | No |
| `36.0` to `37.5` C (`<= 37.5`) | `0` | No |
| `37.6` to `38.5` C (`<= 38.5`) | `+2` | No |
| `38.6` to `39.5` C (`<= 39.5`) | `+3` | No |
| `> 39.5` C | `+4` | Yes (very high temperature) |

Blood pressure (`blood_pressure`, evaluated top down):

| Condition | Points | Emergency Alert |
| --- | --- | --- |
| Systolic `>= 180` or diastolic `>= 120` | `+4` | Yes (very high blood pressure) |
| Systolic `< 90` or diastolic `< 60` | `+3` | Only if systolic `< 90` |
| Systolic `>= 140` or diastolic `>= 90` | `+2` | No |
| Systolic `>= 130` or diastolic `>= 85` | `+1` | No |
| Otherwise (`90/60` to `129/84`) | `0` | No |

Heart rate (`heart_rate`, evaluated top down):

| Condition | Points | Emergency Alert |
| --- | --- | --- |
| `< 45` bpm | `+3` | Yes (very low heart rate) |
| `45` to `49` bpm (`< 50`) | `+3` | No |
| `50` to `59` bpm (`< 60`) | `+1` | No |
| `60` to `100` bpm (`<= 100`) | `0` | No |
| `101` to `120` bpm (`<= 120`) | `+2` | No |
| `121` to `130` bpm (`<= 130`) | `+4` | No |
| `> 130` bpm | `+4` | Yes (very high heart rate) |

Age caution modifier (`age_caution`, only applied when `patient_age is not None`):

| Condition | Points |
| --- | --- |
| `patient_age < 5` (0 to 4) or `patient_age >= 65` (65 to 120) | `+1` |
| `5` to `64` | `0` |

Emergency warning symptoms (`emergency_symptoms`, each triggers an emergency alert and forces `High` priority):

| Symptom | Points |
| --- | --- |
| `Chest pain or pressure` | `+5` |
| `Difficulty breathing or shortness of breath` | `+5` |
| `Confusion or sudden disorientation` | `+5` |
| `Fainting or loss of consciousness` | `+5` |
| `Severe bleeding` | `+5` |
| `Sudden weakness or numbness on one side` | `+5` |
| `Bluish lips or face` | `+5` |

Standard configured symptoms (`standard_symptoms`):

| Symptom | Points |
| --- | --- |
| `Persistent vomiting or diarrhea` | `+2` |
| `Dizziness or lightheadedness` | `+2` |
| `Severe headache` | `+2` |
| `High fever with chills` | `+2` |
| `Persistent cough` | `+1` |
| `Sore throat` | `+1` |
| `Fatigue or weakness` | `+1` |
| `Mild body aches` | `+1` |
| `Nausea` | `+1` |
| `Runny nose` | `+1` |

Custom symptoms (anything not matching either dictionary case insensitively): add `0` points, are preserved in `symptoms`, and append `"Custom symptom noted for manual review (not scored by demonstration rules): <text>."` to `reasons`.

Methods:

| Method | Behavior |
| --- | --- |
| `__init__(rules=None)` | Deep copies `DEFAULT_RULES` and merges overrides if supplied. |
| `_merge_rules(base, overrides)` | Recursively updates nested dictionaries. |
| `get_configured_rules()` | Returns a deep copy of `self.rules` so callers cannot mutate engine state. |
| `get_all_symptoms()` | Returns `{"emergency": [...], "standard": [...]}` symptom label lists. |
| `validate_vitals(temperature_c, systolic_bp, diastolic_bp, heart_rate)` | Validates types, rejects booleans, enforces physiological ranges and `diastolic_bp < systolic_bp`, rounds temperature to 1 decimal, returns 4 tuple. |
| `_clean_symptoms(symptoms)` | Accepts `None`, comma separated `str`, `list`, or `tuple`; strips whitespace and deduplicates case insensitively. |
| `_evaluate_temperature(temp)` | Returns `(score, reasons, alerts)` for temperature rules. |
| `_evaluate_blood_pressure(systolic, diastolic)` | Returns `(score, reasons, alerts)` for BP rules. |
| `_evaluate_heart_rate(heart_rate)` | Returns `(score, reasons, alerts)` for heart rate rules. |
| `_evaluate_symptoms(symptoms)` | Scores emergency and standard symptoms case insensitively, logs custom symptoms, normalizes matching labels to canonical capitalization. |
| `_determine_priority(score, emergency_alerts)` | Forces `"High"` when `emergency_alerts` is non empty; otherwise compares score to `high_score` and `moderate_score`. |
| `assess(...)` | Runs validation, evaluates vitals, symptoms, and optional age caution, adds a baseline explanation string if `reasons` is empty, determines priority, and returns an `Assessment`. |
| `get_priority_guidance(priority, has_emergency=False)` (staticmethod) | Returns plain text safety guidance tailored to emergency alert state or priority tier. Always cautions against treating a `Low` result as medically safe. |

#### `modules/patient_manager.py`

Defines `PatientManager`, handling all CSV reads, writes, ID generation, lookups, updates, and history queries.

Column constants:
* `PATIENT_COLUMNS`: `["patient_id", "name", "age", "gender", "created_at"]`
* `ASSESSMENT_COLUMNS`: `["assessment_id", "patient_id", "temperature_c", "systolic_bp", "diastolic_bp", "heart_rate", "symptoms", "risk_score", "priority", "reasons", "emergency_alerts", "assessment_date"]`

Default paths: `data/patients.csv` and `data/assessments.csv` resolved relative to `Path(__file__).resolve().parent.parent / "data"`. Custom paths can be passed to `__init__` (used by unit tests with `TemporaryDirectory`).

Methods:

| Method | Behavior |
| --- | --- |
| `ensure_files()` | Calls `_ensure_csv` for both CSV files. |
| `_ensure_csv(file_path, columns)` | Creates parent directories and writes header row if the file is missing or 0 bytes. |
| `_generate_next_id(existing_ids, prefix)` | Finds the largest integer suffix among IDs starting with `prefix` (case insensitive) and returns `f"{prefix}{max_num + 1:03d}"` (for example `P013`, `A019`). |
| `generate_patient_id()` | Loads patients and returns next `"P"` ID. |
| `generate_assessment_id()` | Loads assessments and returns next `"A"` ID. |
| `load_patients()` | Ensures files exist, reads rows with `csv.DictReader`, skips blank rows, builds `Patient` objects via `Patient.from_dict`. |
| `save_patients(patients)` | Rewrites `patients.csv` with UTF-8 encoding and `newline=""`. |
| `register_patient(name, age, gender, patient_id=None)` | Auto generates ID if omitted, validates `Patient`, rejects case insensitive duplicate IDs with `ValueError`, appends and saves. |
| `get_patient_by_id(patient_id)` | Case insensitive lookup returning `Patient` or `None`. |
| `search_patients(query="")` | Returns all patients for blank query; otherwise case insensitive substring match on `patient_id` or `name`. |
| `update_patient(patient_id, name=None, age=None, gender=None)` | Finds patient case insensitively, calls atomic `update_details`, rewrites CSV, returns updated `Patient`. Raises `ValueError` if missing. |
| `load_assessments()` | Ensures files exist, reads rows, skips blank rows, constructs `Assessment` objects via `Assessment.from_dict`. |
| `save_assessments(assessments)` | Rewrites `assessments.csv` with UTF-8 encoding and `newline=""`. |
| `save_assessment(assessment)` | Verifies `isinstance(assessment, Assessment)` (`TypeError` otherwise), verifies `patient_id` is registered, rejects duplicate `assessment_id` (`ValueError`), appends and saves. |
| `get_patient_history(patient_id)` | Returns assessments matching `patient_id` sorted descending by `(assessment_date, assessment_id)`. |
| `get_recent_assessments(limit=10)` | Joins assessments in memory with `patients_map`, sorts descending by `(assessment_date, assessment_id)`, returns list of flattened dictionaries (using `"Unknown"` and `None` if patient metadata is missing). |

#### `modules/data_analysis.py`

Defines `DataAnalysis` using Pandas, NumPy, Matplotlib, and Seaborn.

Class constants:
* `PRIORITY_ORDER = ["Low", "Moderate", "High"]`
* `PRIORITY_COLORS = {"Low": "#2E7D6B", "Moderate": "#B57A1A", "High": "#B43E3A"}`
* `ACCENT_COLOR = "#1B4D63"`
* `SLATE_COLOR = "#475569"`

Methods:

| Method | Behavior |
| --- | --- |
| `__init__(patients_path=None, assessments_path=None)` | Sets CSV paths (defaults to `data/`) and applies `_apply_chart_theme()`. |
| `_apply_chart_theme()` | Sets Seaborn `whitegrid` theme (`font_scale=0.95`) and updates Matplotlib `rcParams` to match the slate/white UI palette. |
| `_read_csv_safe(path, columns)` | Returns empty DataFrame with expected columns if file is missing, 0 bytes, or triggers `pd.errors.EmptyDataError`. Reads values as `str` first and backfills missing columns with `""`. |
| `load_patients_df()` | Coerces `age` with `pd.to_numeric(..., errors="coerce")`; fills blank `name` with `""` and `gender` with `"Unknown"`. |
| `load_assessments_df()` | Coerces `temperature_c`, `systolic_bp`, `diastolic_bp`, `heart_rate`, and `risk_score` to numeric; fills text columns; adds boolean `has_emergency` column (`emergency_alerts.str.strip().ne("")`). |
| `get_merged_df()` | Left merges assessments with `patients_df[["patient_id", "name", "age", "gender"]]` on `patient_id`. Handles empty assessments or empty patients gracefully. |
| `filter_records(priorities=None, genders=None, age_range=None)` | Applies optional priority list, gender list, and inclusive `(low_age, high_age)` filter on rows with non null `age`; resets index. |
| `_safe_mean(series)` | Converts to numeric float NumPy array after dropping NaN; returns `float(np.mean(...))` or `None`. |
| `_safe_std(series)` | Same cleaning; returns `float(np.std(...))` (population SD, `ddof=0`) or `None`. |
| `get_summary_metrics(df=None, patients_df=None)` | Returns dictionary containing `total_patients`, `total_assessments`, `low_count`, `moderate_count`, `high_count`, `emergency_count`, `average_age`, `average_temperature`, `average_heart_rate`, `average_systolic_bp`, `average_diastolic_bp`, `average_risk_score`, `std_temperature`, and `std_heart_rate`. |
| `get_priority_distribution(df=None)` | Returns DataFrame with columns `priority`, `count`, `percentage` (rounded to 1 decimal) ordered `Low`, `Moderate`, `High`. |
| `get_symptom_frequency(df=None, top_n=10)` | Splits `symptoms` on `"; "`, counts occurrences with `collections.Counter`, returns top `top_n` rows with columns `symptom`, `count`. |
| `get_age_group_priority(df=None)` | Bins ages using `pd.cut` with edges `[-1, 17, 34, 49, 64, 120]` into labels `"Under 18"`, `"18 to 34"`, `"35 to 49"`, `"50 to 64"`, `"65+"`, then computes `pd.crosstab` against `priority` with all three priority columns guaranteed. |
| `_empty_figure(message, figsize=(6.0, 3.6))` | Creates a clean centered text placeholder Matplotlib figure with hidden axes and spines. |
| `create_priority_chart(df=None)` | Vertical bar chart (`Assessment Priority Distribution`) with count and percentage annotations, integer y ticks, color coded by priority. |
| `create_age_distribution_chart(patients_df=None)` | Seaborn histogram (`Registered Patient Age Distribution`) with dynamic bin count (`min(8, max(3, nunique))`) and dashed red mean vertical line. |
| `create_vitals_scatter_chart(df=None)` | Seaborn scatter plot (`Temperature vs Heart Rate by Priority`) with hue ordered `Low`, `Moderate`, `High`. |
| `create_symptom_frequency_chart(df=None, top_n=10)` | Horizontal bar chart (`Most Frequent Reported Symptoms`) sorted ascending so the highest count appears at the top, height scaled dynamically by row count. |
| `create_blood_pressure_chart(df=None)` | Seaborn scatter plot (`Blood Pressure Readings by Priority`) with `diastolic_bp` on x axis and `systolic_bp` on y axis. |

---

### UI Pages (`pages/`)

Every page calls `render()` directly at the bottom of the module so Streamlit executes it whenever `navigation.run()` loads that page.

#### `pages/dashboard.py`

* `render_kpi(label, value, subtitle="", tone="")`: renders a `.kpi-card` HTML block with optional `tone` (`low`, `moderate`, `high`) color modifier.
* `render()`:
  * Shows header and disclaimer banner.
  * Computes `metrics = DataAnalysis().get_summary_metrics()` across the full dataset.
  * Displays 5 KPI columns: `Total Patients` (subtitle average age), `Total Assessments` (subtitle emergency alert count), `Low Priority`, `Moderate Priority`, `High Priority`.
  * Displays 2 side by side charts (`create_priority_chart` and `create_vitals_scatter_chart`), closing both figures with `plt.close(...)` after `st.pyplot(...)`.
  * Displays the 10 most recent assessments from `PatientManager.get_recent_assessments(limit=10)` with human readable column names, or an info message if empty.

#### `pages/registration.py`

* Shows header, privacy banner, and preview of `manager.generate_patient_id()`.
* Uses `st.form("patient_registration_form", clear_on_submit=True)` with:
  * `Patient Name` text input
  * `Age (years)` number input (`0` to `120`, default `30`, step `1`)
  * `Gender` selectbox from `Patient.VALID_GENDERS`
* On submit, calls `manager.register_patient(...)` and shows success message or catches `ValueError` and renders `st.error`.
* Displays the 8 most recently registered patients in reverse order (newest first).

#### `pages/assessment.py`

* `render_result(patient, result, guidance)`:
  * Escapes `patient.name`, `patient.patient_id`, `result.assessment_id`, alert messages, and `guidance` with `html.escape` before embedding in HTML cards.
  * If `result.has_emergency_alert()` is `True`, displays the crimson `.emergency-box` listing every alert string.
  * Displays `.result-card` showing assessment ID, patient identity, color coded priority pill, demonstration risk score, entered vitals, and safe guidance.
  * Lists each reason string under `Rule Evaluation Details` and prints `Recorded Symptoms` if present.
* `render()`:
  * Shows info message and returns early if no patients exist.
  * Maps dropdown labels (`"<id> | <name> (Age <age>, <gender>)"`) to `Patient` objects.
  * Uses `st.form("new_assessment_form")` with default baseline vitals: temperature `36.8` C (`30.0` to `45.0`), systolic BP `120` (`50` to `300`), diastolic BP `80` (`30` to `200`), heart rate `75` (`20` to `250`).
  * Provides two `st.multiselect` boxes (`emergency` and `standard` groups from `analyzer.get_all_symptoms()`) plus an optional comma separated text input for custom symptoms.
  * On submit, combines selected symptoms and split custom entries, generates the next assessment ID, calls `analyzer.assess(...)`, saves via `manager.save_assessment(result)`, shows confirmation, and calls `render_result(...)`. Catches `ValueError` and `TypeError`.

#### `pages/records.py`

* Pops `record_update_message` from `st.session_state` on load so confirmation messages survive `st.rerun()`.
* Provides a search input calling `manager.search_patients(search_query)`. Returns early with an info notice if no records match.
* Displays matching patients table and a selectbox to pick one patient.
* Splits the lower layout into two columns (`[3, 2]`):
  * Left (`Assessment History`): loads `manager.get_patient_history(...)`, builds display DataFrame (joining `symptoms` with `", "` and `reasons` with `" | "`), and provides a CSV download button named `{patient_id}_history.csv`.
  * Right (`Update Patient Details`): form keyed `update_patient_{patient_id}` prefilled with current name, age, and gender. On submit, calls `manager.update_patient(...)`, stores the success banner text in `st.session_state["record_update_message"]`, and triggers `st.rerun()`.

#### `pages/analytics.py`

* `format_metric(value, unit="", decimals=1)`: formats numeric metric or returns `"N/A"` when `None`.
* `render()`:
  * Loads `patients_df` and `merged_df`. Shows an info notice and returns early if no assessments exist.
  * Three filter controls: `Priority` multiselect (all selected by default), `Gender` multiselect (sorted unique values present in dataset), and `Age Range` slider (shows a static caption instead of a slider when `min_age == max_age` to avoid Streamlit single value slider error).
  * Calls `analyzer.filter_records(...)`. If empty, shows a warning and returns early.
  * Subsets `patients_df` to `filtered_patient_ids` so age metrics reflect only patients appearing in the filtered assessments.
  * Displays 5 `st.metric` cards: Average Age, Average Temp (with SD delta), Average Heart Rate (with SD delta), Average BP (`sys/dia` with `"mmHg"` label), and Average Risk Score (2 decimals).
  * Renders 4 tabs:
    1. `Priority and Age`: priority bar chart, age histogram, priority breakdown table, age group by priority crosstab table.
    2. `Vitals Correlations`: temperature vs heart rate scatter plot, BP scatter plot.
    3. `Symptoms`: symptom frequency chart (`top_n=10`) and frequency table (`top_n=20`).
    4. `Filtered Table`: merged filtered table of 13 columns plus download button named `filtered_triage_records.csv`.
  * Calls `plt.close(...)` after rendering every Matplotlib figure.

#### `pages/about.py`

* Displays project overview and a safety/privacy checklist banner.
* Instantiates `RiskAnalyzer()` and calls `get_configured_rules()` so displayed thresholds, weights, and symptoms always stay in sync with the actual rule engine.
* Renders tables for emergency warning symptoms, standard symptoms, vital sign demonstration thresholds, OOP class responsibilities, and the three student team division.

---

### Automated Tests (`tests/test_triage.py`)

Uses Python's built in `unittest` framework. Imports analytics packages inside a `try/except ImportError` block, configures Matplotlib to use the non interactive `Agg` backend, and sets `HAS_ANALYTICS_LIBS`. `TestDataAnalysis` is decorated with `@unittest.skipUnless(HAS_ANALYTICS_LIBS, ...)` so core tests still run when analytics packages are absent.

File based tests use `tempfile.TemporaryDirectory()` so tests never modify `data/patients.csv` or `data/assessments.csv`.

All 18 unit tests:

| Test Class | Test Method | What It Verifies |
| --- | --- | --- |
| `TestPatient` | `test_valid_patient_and_normalization` | Whitespace trimming, case insensitive gender normalization, `__str__` output |
| `TestPatient` | `test_invalid_inputs_raise_value_error` | Empty ID, blank name, boolean age, `< 0`, `> 120`, float age, unknown gender |
| `TestPatient` | `test_atomic_update_details` | Failed age update preserves original name and age; valid update applies all fields |
| `TestPatient` | `test_from_dict_round_trip` | `get_details()` followed by `from_dict()` produces identical data |
| `TestAssessment` | `test_valid_assessment_csv_round_trip` | Case insensitive deduplication, `has_emergency_alert()`, `to_csv_dict()` to `from_dict()` round trip |
| `TestAssessment` | `test_invalid_vitals_raise_value_error` | Out of range temp, equal/inverted BP, out of range HR, boolean systolic BP |
| `TestAssessment` | `test_invalid_priority_and_negative_score` | Negative `risk_score` and unrecognized `priority` raise `ValueError` |
| `TestRiskAnalyzer` | `test_baseline_low_priority` | Normal vitals and age 30 produce score 0, `Low`, no alert, and safety disclaimer guidance |
| `TestRiskAnalyzer` | `test_moderate_priority_boundary` | Score 3 (`38.0` C + `Fatigue or weakness`) yields `Moderate` without alert |
| `TestRiskAnalyzer` | `test_high_priority_by_combined_score_without_emergency` | Score `>= 6` yields `High` with no emergency alert |
| `TestRiskAnalyzer` | `test_emergency_symptom_forces_high_and_alert` | Normal vitals + `Chest pain or pressure` forces `High` and alert |
| `TestRiskAnalyzer` | `test_critical_vital_triggers_emergency` | `39.8` C forces `High` and alert |
| `TestRiskAnalyzer` | `test_age_caution_and_custom_symptom` | Age 70 adds `+1` caution; custom symptom `"Mild rash"` is noted without scoring |
| `TestRiskAnalyzer` | `test_custom_rules_do_not_mutate_defaults` | Instance overrides leave `RiskAnalyzer.DEFAULT_RULES` unchanged |
| `TestPatientManager` | `test_register_search_update_patient` | Auto IDs (`P001`, `P002`), case insensitive duplicate rejection, search, update, missing ID error |
| `TestPatientManager` | `test_save_and_retrieve_assessment_history` | Duplicate assessment rejection, unregistered patient rejection, descending history sort, `get_recent_assessments(limit=1)` |
| `TestDataAnalysis` | `test_empty_dataset_handling` | Zero counts, `None` averages, placeholder figure renders without error |
| `TestDataAnalysis` | `test_metrics_filters_and_charts` | Summary metrics accuracy, priority/gender filtering, all 5 chart builders run cleanly |

---

### Sample Data (`data/`)

#### `data/patients.csv`

Header: `patient_id,name,age,gender,created_at`

Contains 12 fictional patients (`P001` through `P012`) registered between `2026-11-10` and `2026-11-29`:
* Gender counts: 5 `Female`, 5 `Male`, 1 `Other`, 1 `Prefer not to say`.
* Age range: 4 (`P005`) to 71 (`P008`), covering both age caution bands (`< 5` and `>= 65`).

#### `data/assessments.csv`

Header: `assessment_id,patient_id,temperature_c,systolic_bp,diastolic_bp,heart_rate,symptoms,risk_score,priority,reasons,emergency_alerts,assessment_date`

Contains 18 assessments (`A001` through `A018`) dated `2026-12-01` to `2026-12-22`:
* `Low`: 6 (`A001`, `A006`, `A009`, `A014`, `A016`, `A017`)
* `Moderate`: 5 (`A002`, `A003`, `A007`, `A011`, `A013`)
* `High`: 7 (`A004`, `A005`, `A008`, `A010`, `A012`, `A015`, `A018`)
  * 5 assessments carry emergency alerts (`A004`, `A008`, `A010`, `A012`, `A015`; `A012` triggers two individual alerts: high temperature and high heart rate).
  * 2 assessments reach `High` strictly by combined score without an emergency alert (`A005` with score 8 and `A018` with score 9).
  * `A010` demonstrates emergency override: numeric score is 5, yet `Difficulty breathing or shortness of breath` forces `High` priority.

---

### Documentation, Reports, and Other Directories

| Path | Purpose |
| --- | --- |
| `README.md` | Quick start guide, installation steps, test command, page overview table, sample dataset summary, and links to docs and report |
| `docs/VIVA_GUIDE.md` | Plain language module walkthroughs and likely examiner questions organized by student role |
| `docs/TEST_CASES.md` | Recorded `unittest` output (before external analytics installs), functional test case matrix (`TC01` to `TC16`), seeded dataset statistics, and manual Streamlit checklist |
| `docs/COMPLETE_PROJECT_GUIDE.md` | This comprehensive technical reference |
| `reports/Smart_Patient_Triage_Report.pdf` | Printable binary project report (255,294 bytes) |
| `assets/` | Empty directory reserved for static media assets |
| `.venv/` | Local Python virtual environment ignored by Git |

## Notable Implementation Details and Edge Cases

These behaviors come directly from the current code and are worth knowing when maintaining or presenting the project:

* Low diastolic vs low systolic BP alerts: in `RiskAnalyzer._evaluate_blood_pressure`, systolic `< 90` triggers both `+3` points and an emergency alert, whereas diastolic `< 60` adds `+3` points without an emergency alert. `pages/about.py` documents this accurately.
* Gap between scoring and alert thresholds for heart rate: HR `< 50` adds `+3` points, but the emergency alert triggers strictly below `45`. HR `> 120` adds `+4` points, but the emergency alert triggers strictly above `130`.
* Temperature boundary behavior: `35.0` C gets `+1` (not `+3`), `36.0` C gets `0`, `37.5` C gets `0`, `38.5` C gets `+2`, and `39.5` C gets `+3`. Emergency alerts fire strictly below `35.0` or above `39.5`.
* Blood pressure rule precedence: `very_high` (`>= 180` systolic or `>= 120` diastolic) is checked before `low` (`< 90` systolic or `< 60` diastolic), so an isolated combination like `185/55` matches `very_high`.
* Symptom delimiter mismatch to keep in mind: `pages/assessment.py` and `RiskAnalyzer._clean_symptoms` split text inputs on `","`, while `Assessment.to_csv_dict` and `Assessment.from_dict` serialize lists with `"; "`. A custom symptom containing `"; "` would split into separate entries after reloading from CSV.
* HTML escaping in `pages/assessment.py`: `render_result` escapes values inside its custom HTML cards using `html.escape`. `Recorded Symptoms` uses `st.markdown` directly on joined symptom strings, while rule evaluation reasons use `st.write`.
* Whole file CSV writes: `PatientManager.save_patients` and `save_assessments` overwrite the entire CSV on each save or update without file locking, which works for single user classroom demos but is not designed for concurrent writes.
* Manual CSV corruption: `PatientManager.load_patients` and `load_assessments` do not catch `ValueError` from malformed rows, whereas `DataAnalysis` coerces invalid numeric cells to `NaN` with `errors="coerce"`.
* Missing patient join rows in analytics: `DataAnalysis.get_merged_df` keeps assessments whose `patient_id` does not exist in `patients.csv` (`name`, `age`, `gender` become `NaN`). When `age_range` is active in `DataAnalysis.filter_records`, rows with `NaN` age are excluded.
* Population standard deviation: `DataAnalysis._safe_std` calls `np.std(values)` with NumPy's default `ddof=0` (population SD, not sample SD `ddof=1`).
* Intentional validation duplication: `Patient`, `Assessment`, and `RiskAnalyzer` each validate inputs locally so every class can be instantiated and taught independently.

## Common Commands

Run the dashboard from inside `Smart_Patient_Triage/`:

```bash
source .venv/bin/activate
streamlit run app.py
```

On Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
streamlit run app.py
```

Run the full unit test suite:

```bash
python3 -m unittest discover -s tests -v
```

Syntax check all Python files without launching the server:

```bash
python3 -m py_compile app.py modules/*.py pages/*.py tests/*.py
```

## Where to Make Common Changes

| Goal | Files to Update |
| --- | --- |
| Adjust scoring thresholds, weights, or symptom lists | `modules/risk_analyzer.py` (`DEFAULT_RULES`); `pages/about.py` updates automatically |
| Add a new patient field | `modules/patient.py`, `modules/patient_manager.py` (`PATIENT_COLUMNS`), `data/patients.csv`, `pages/registration.py`, `pages/records.py`, `tests/test_triage.py` |
| Add a new vital sign or assessment field | `modules/assessment.py`, `modules/risk_analyzer.py`, `modules/patient_manager.py` (`ASSESSMENT_COLUMNS`), `data/assessments.csv`, `pages/assessment.py`, `pages/records.py`, `modules/data_analysis.py`, `tests/test_triage.py` |
| Add a new chart | `modules/data_analysis.py`, `pages/dashboard.py` or `pages/analytics.py`, `tests/test_triage.py` |
| Add a new page | Create `pages/<new_page>.py` and register an `st.Page` entry in `app.py` |
| Change colors or font | `.streamlit/config.toml`, `CUSTOM_CSS` in `app.py`, and color constants in `modules/data_analysis.py` |

## Team Division

| Role | Assigned Files | Responsibilities |
| --- | --- | --- |
| Student 1: AI Algorithm and OOP Development | `modules/patient.py`, `modules/assessment.py`, `modules/risk_analyzer.py` | Domain classes, validation, configurable rule engine, warning symptom logic, and engine tests |
| Student 2: Patient Data Management and Analytics | `modules/patient_manager.py`, `modules/data_analysis.py` | CSV persistence, ID generation, search/update, Pandas filtering, NumPy stats, and Matplotlib/Seaborn charts |
| Student 3: GUI Development and Integration | `app.py`, `pages/dashboard.py`, `pages/registration.py`, `pages/assessment.py`, `pages/records.py`, `pages/analytics.py`, `pages/about.py` | Streamlit layout, styling, navigation, forms, result cards, and module integration |
