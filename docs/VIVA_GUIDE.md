# University Viva Preparation Guide

This guide explains every module in plain language and lists likely examiner questions with concise answers. Each student should review their assigned modules and also understand how data flows through the full system.

## End to End Data Flow

1. A user opens the Streamlit interface via `app.py`, which registers all six pages through `st.navigation`.
2. On **Patient Registration**, the form calls `PatientManager.register_patient`, which constructs a validated `Patient` object and writes it to `data/patients.csv`.
3. On **New Assessment**, the form calls `RiskAnalyzer.assess`, which validates vital signs, scores configured demonstration rules, flags emergency warnings, and returns an `Assessment` object.
4. `PatientManager.save_assessment` verifies the patient exists and appends the serialized `Assessment` row to `data/assessments.csv`.
5. On **Dashboard** and **Analytics**, `DataAnalysis` loads both CSV files with Pandas, merges them on `patient_id`, computes averages and standard deviations with NumPy, and builds Matplotlib and Seaborn figures.
6. On **Patient Records**, `PatientManager` searches records by ID or name, returns descending assessment history, and saves atomic updates back to `data/patients.csv`.

## Student 1: AI Algorithm and OOP Development

### `modules/patient.py` (`Patient`)

* Purpose: Represents a single registered patient and guarantees valid fields.
* Attributes: `patient_id`, `name`, `age`, `gender`, `created_at`.
* Key methods: `_validate_text`, `_validate_age`, `_validate_gender`, `update_details`, `get_details`, `get_summary`, `from_dict`, `__str__`.
* Key design detail: `update_details` validates all new values before changing any attribute, so a bad age cannot leave the name half updated. It also rejects Python booleans passed as `age` because `isinstance(True, int)` is `True` in Python.

### `modules/assessment.py` (`Assessment`)

* Purpose: Represents one completed triage assessment result.
* Attributes: `assessment_id`, `patient_id`, `temperature_c`, `systolic_bp`, `diastolic_bp`, `heart_rate`, `symptoms`, `risk_score`, `priority`, `reasons`, `emergency_alerts`, `assessment_date`.
* Key methods: `has_emergency_alert`, `get_details`, `to_csv_dict`, `get_summary`, `from_dict`, `__str__`.
* Key design detail: `to_csv_dict` joins list fields with `; ` so CSV cells remain human readable, and `from_dict` splits them back into Python lists when loading.

### `modules/risk_analyzer.py` (`RiskAnalyzer`)

* Purpose: Rule based scoring and warning detection engine using configurable educational demonstration rules.
* Attributes: `RULE_NOTICE`, `DEFAULT_RULES`, instance copy `self.rules`.
* Key methods: `get_configured_rules`, `get_all_symptoms`, `validate_vitals`, `assess`, `get_priority_guidance`.
* How priority works:
  * If any emergency warning symptom or critical vital threshold triggers, priority is always `High` regardless of the numeric score.
  * Otherwise score 6 or higher is `High`, score 3 to 5 is `Moderate`, and score 0 to 2 is `Low`.
* Key design detail: `copy.deepcopy` clones `DEFAULT_RULES` in `__init__` so custom rules passed to one analyzer instance never alter defaults for other instances.

### Likely Viva Questions for Student 1

* **What makes this Object Oriented Programming?** Data and behavior are bundled into classes (`Patient`, `Assessment`, `RiskAnalyzer`) with constructors (`__init__`), instance attributes (`self.*`), validation methods, and string representations (`__str__`).
* **What type of AI is this?** Deterministic rule based AI (an expert style system using explicit `if/elif` rules and weighted scoring). It is explainable because every point added appends a clear reason string.
* **Why is rule based AI not machine learning?** It does not train on historical datasets to discover patterns. Rules are manually configured by developers and transparently displayed in the About page.
* **Why check `diastolic_bp >= systolic_bp`?** Diastolic pressure must be lower than systolic pressure. Checking this catches inverted or mistyped readings early.
* **Does a Low result mean the patient is healthy?** No. The rules are educational demonstrations only, so the guidance always tells users to consult a healthcare professional if symptoms persist, worsen, or cause concern.

## Student 2: Patient Data Management and Analytics

### `modules/patient_manager.py` (`PatientManager`)

* Purpose: Handles persistent CSV storage and CRUD operations without requiring external databases.
* Key methods: `ensure_files`, `generate_patient_id`, `generate_assessment_id`, `load_patients`, `save_patients`, `register_patient`, `get_patient_by_id`, `search_patients`, `update_patient`, `load_assessments`, `save_assessment`, `get_patient_history`, `get_recent_assessments`.
* Key design detail: Uses Python's standard `csv` module with `encoding="utf-8"` and `newline=""`. Missing or empty CSV files are initialized automatically with header rows. Duplicate IDs and assessments for unregistered patients raise clear `ValueError` exceptions.

### `modules/data_analysis.py` (`DataAnalysis`)

* Purpose: Reads CSV files into Pandas DataFrames, performs statistical summaries with NumPy, and creates Matplotlib and Seaborn figures.
* Key methods: `load_patients_df`, `load_assessments_df`, `get_merged_df`, `filter_records`, `get_summary_metrics`, `get_priority_distribution`, `get_symptom_frequency`, `get_age_group_priority`, `create_priority_chart`, `create_age_distribution_chart`, `create_vitals_scatter_chart`, `create_symptom_frequency_chart`, `create_blood_pressure_chart`.
* Key design detail: Checks for empty CSV files before calling `pd.read_csv` and returns an empty typed DataFrame instead of raising `EmptyDataError`. Uses `np.mean` and `np.std` inside `_safe_mean` and `_safe_std` so empty datasets return `None` cleanly.

### Likely Viva Questions for Student 2

* **Why keep both `patients.csv` and `assessments.csv` instead of one file?** One patient can have many assessments over time. Splitting them avoids duplicating patient details and makes updates (such as fixing a patient name) apply everywhere once joined on `patient_id`.
* **How do you combine both files for analytics?** `DataAnalysis.get_merged_df` performs a left merge on `patient_id` so every assessment keeps its corresponding patient age and gender.
* **Where are NumPy and Pandas used?** Pandas handles DataFrame loading, type conversion (`pd.to_numeric`), filtering with boolean masks, `merge`, `cut`, `crosstab`, and `value_counts`. NumPy computes `np.mean` and `np.std` over cleaned numeric arrays.
* **What happens if a CSV file is empty or deleted?** `PatientManager.ensure_files` recreates it with headers, and `DataAnalysis` displays an empty figure message instead of crashing.
* **Why pass `newline=""` when opening CSV files in Python?** Python's `csv` module controls line endings itself; passing `newline=""` prevents extra blank lines between rows on Windows.

## Student 3: GUI Development and Integration

### `app.py` and `.streamlit/config.toml`

* Purpose: Entry point for Streamlit that configures page layout, calm slate and teal theme colors, shared sidebar disclaimer, and explicit page ordering via `st.navigation` and `st.Page`.
* Why `st.navigation` is used: Streamlit otherwise auto labels pages from filenames. Explicit navigation gives clean titles (`Dashboard`, `Patient Registration`, `New Assessment`, `Patient Records`, `Analytics`, `About the Project`).

### Pages in `pages/`

* `dashboard.py`: Five KPI cards, priority bar chart, temperature vs heart rate scatter plot, and recent assessments table.
* `registration.py`: Registration form with next ID preview, age and gender inputs, validation feedback, and recent patient list.
* `assessment.py`: Patient dropdown, vital sign inputs, emergency and standard symptom selectors, optional custom symptoms, prominent emergency warning banner, result card, reasons list, and safe guidance.
* `records.py`: Case insensitive search by ID or name, descending assessment history, CSV history download button, and update patient form using `st.session_state` to keep confirmation messages visible across reruns.
* `analytics.py`: Priority, gender, and age range filters, NumPy summary metrics, tabbed charts (Priority and Age, Vitals Correlations, Symptoms, Filtered Table), and filtered CSV download.
* `about.py`: Project overview, safety and privacy rules, live demonstration rules read straight from `RiskAnalyzer`, OOP architecture table, and three student division.

### Likely Viva Questions for Student 3

* **How does Streamlit handle form submission?** Wrapping inputs inside `st.form` batches edits until the user clicks the submit button, preventing unnecessary reruns on every keystroke.
* **Why call `plt.close(fig)` after `st.pyplot(fig)`?** Matplotlib keeps figures open in memory until closed. Closing each figure prevents memory buildup when users interact with filters repeatedly.
* **Why use `html.escape` when rendering patient names and custom symptoms inside HTML cards?** It prevents user entered `<script>` or HTML tags from breaking layout or injecting markup.
* **Why use `st.session_state` on the Patient Records update page?** Calling `st.rerun()` reloads the page immediately; saving the message in `st.session_state` lets the success banner appear after the reload.
* **How do `modules/assessment.py` and `pages/assessment.py` avoid colliding?** They live in separate folders, and pages always import the class explicitly as `from modules.assessment import Assessment` (or through `RiskAnalyzer`).
