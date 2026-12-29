# Test Cases and Recorded Outputs

## Automated Unit Test Suite

Run command (executed from `Smart_Patient_Triage/`):

```bash
python3 -m unittest discover -s tests -v
```

Recorded output on Python 3.15.3 before installing external analytics packages:

```text
py_compile: OK
test_invalid_priority_and_negative_score (test_triage.TestAssessment.test_invalid_priority_and_negative_score) ... ok
test_invalid_vitals_raise_value_error (test_triage.TestAssessment.test_invalid_vitals_raise_value_error) ... ok
test_valid_assessment_csv_round_trip (test_triage.TestAssessment.test_valid_assessment_csv_round_trip) ... ok
test_empty_dataset_handling (test_triage.TestDataAnalysis.test_empty_dataset_handling) ... skipped 'pandas, numpy, matplotlib, and seaborn are not installed yet'
test_metrics_filters_and_charts (test_triage.TestDataAnalysis.test_metrics_filters_and_charts) ... skipped 'pandas, numpy, matplotlib, and seaborn are not installed yet'
test_atomic_update_details (test_triage.TestPatient.test_atomic_update_details) ... ok
test_from_dict_round_trip (test_triage.TestPatient.test_from_dict_round_trip) ... ok
test_invalid_inputs_raise_value_error (test_triage.TestPatient.test_invalid_inputs_raise_value_error) ... ok
test_valid_patient_and_normalization (test_triage.TestPatient.test_valid_patient_and_normalization) ... ok
test_register_search_update_patient (test_triage.TestPatientManager.test_register_search_update_patient) ... ok
test_save_and_retrieve_assessment_history (test_triage.TestPatientManager.test_save_and_retrieve_assessment_history) ... ok
test_age_caution_and_custom_symptom (test_triage.TestRiskAnalyzer.test_age_caution_and_custom_symptom) ... ok
test_baseline_low_priority (test_triage.TestRiskAnalyzer.test_baseline_low_priority) ... ok
test_critical_vital_triggers_emergency (test_triage.TestRiskAnalyzer.test_critical_vital_triggers_emergency) ... ok
test_custom_rules_do_not_mutate_defaults (test_triage.TestRiskAnalyzer.test_custom_rules_do_not_mutate_defaults) ... ok
test_emergency_symptom_forces_high_and_alert (test_triage.TestRiskAnalyzer.test_emergency_symptom_forces_high_and_alert) ... ok
test_high_priority_by_combined_score_without_emergency (test_triage.TestRiskAnalyzer.test_high_priority_by_combined_score_without_emergency) ... ok
test_moderate_priority_boundary (test_triage.TestRiskAnalyzer.test_moderate_priority_boundary) ... ok

Ran 18 tests in 0.012s
OK (skipped=2)
```

Once `requirements.txt` is installed, re run the exact same command so both `TestDataAnalysis` tests also execute and verify empty dataset handling, NumPy/Pandas metrics, filtering, and all five Matplotlib/Seaborn chart builders.

## Functional Test Case Matrix

| ID | Module | Input / Action | Expected Result | Status |
| --- | --- | --- | --- | --- |
| TC01 | `Patient` | Valid ID `" P001 "`, name `" Sara Ahmed "`, age `28`, gender `"female"` | Whitespace trimmed, gender normalized to `"Female"` | Pass |
| TC02 | `Patient` | Empty ID, whitespace name, `age=True`, `age=-1`, `age=121`, `age=30.5`, unknown gender | Raises `ValueError` | Pass |
| TC03 | `Patient` | `update_details(name="Changed", age=200)` | Raises `ValueError`; original name and age stay unchanged | Pass |
| TC04 | `Assessment` | Diastolic BP equal to or above systolic BP, temp outside 30.0 to 45.0, HR outside 20 to 250 | Raises `ValueError` | Pass |
| TC05 | `Assessment` | `to_csv_dict()` followed by `Assessment.from_dict()` | Exact field match including deduplicated lists | Pass |
| TC06 | `RiskAnalyzer` | Temp 36.8 C, BP 118/76, HR 72, no symptoms, age 30 | Score 0, Low priority, no alert, guidance disclaims safety | Pass |
| TC07 | `RiskAnalyzer` | Temp 38.0 C, BP 122/78, HR 80, `"Fatigue or weakness"`, age 28 | Score 3, Moderate priority, no alert | Pass |
| TC08 | `RiskAnalyzer` | Temp 38.9 C, BP 144/92, HR 108, `"Dizziness or lightheadedness"`, age 45 | Score >= 6, High priority, no emergency alert | Pass |
| TC09 | `RiskAnalyzer` | Normal vitals with `"Chest pain or pressure"` | High priority forced with emergency warning alert | Pass |
| TC10 | `RiskAnalyzer` | Temp 39.8 C, BP 120/78, HR 88 | High priority forced with emergency warning alert | Pass |
| TC11 | `RiskAnalyzer` | Custom symptom `"Mild rash"` with age 70 | Age caution (+1), custom symptom noted for review | Pass |
| TC12 | `RiskAnalyzer` | Custom rule thresholds passed to constructor | Overrides instance only; `DEFAULT_RULES` unchanged | Pass |
| TC13 | `PatientManager` | Register two patients, duplicate ID `"p001"`, search, update, missing ID update | IDs auto increment (`P001`, `P002`), duplicate rejected, search works | Pass |
| TC14 | `PatientManager` | Save assessment for unregistered patient, duplicate assessment ID, query history | Rejects invalid saves; history sorted newest first | Pass |
| TC15 | `DataAnalysis` | Empty CSV files | Zero counts, `None` averages, placeholder figure | Pending install |
| TC16 | `DataAnalysis` | Filter merged CSV, calculate NumPy means, render all 5 charts | Accurate metrics and figures created cleanly | Pending install |

## Seeded Fictional Dataset Summary

Generated directly through `Patient`, `RiskAnalyzer`, and `PatientManager`:

```text
Patients: 12
Assessments: 18
Priorities: {'Low': 6, 'Moderate': 5, 'High': 7}
Emergency alerts: 5
Average age: 40.2
Average temp: 37.42
Average HR: 87.1
Average systolic: 130.1
Average diastolic: 82.9
Average score: 4.33
Genders: {'Female': 5, 'Male': 5, 'Other': 1, 'Prefer not to say': 1}
Top symptoms: [('Sore throat', 2), ('Dizziness or lightheadedness', 2), ('High fever with chills', 2), ('Persistent cough', 2), ('Fatigue or weakness', 2)]
```

Sample rows from `get_recent_assessments(3)`:

```text
{'assessment_id': 'A018', 'patient_id': 'P006', 'patient_name': 'Zain Malik', 'age': 19, 'gender': 'Male', 'temperature_c': 38.9, 'blood_pressure': '144/92', 'heart_rate': 108, 'risk_score': 9, 'priority': 'High', 'emergency_alert': 'No', 'assessment_date': '2026-12-22 15:30:00'}
{'assessment_id': 'A017', 'patient_id': 'P011', 'patient_name': 'Mehwish Javed', 'age': 58, 'gender': 'Female', 'temperature_c': 36.8, 'blood_pressure': '126/80', 'heart_rate': 75, 'risk_score': 1, 'priority': 'Low', 'emergency_alert': 'No', 'assessment_date': '2026-12-20 14:00:00'}
{'assessment_id': 'A016', 'patient_id': 'P007', 'patient_name': 'Amina Siddiqui', 'age': 45, 'gender': 'Female', 'temperature_c': 36.9, 'blood_pressure': '124/80', 'heart_rate': 74, 'risk_score': 1, 'priority': 'Low', 'emergency_alert': 'No', 'assessment_date': '2026-12-18 09:40:00'}
```

## Manual Streamlit Verification Checklist (Run After Installing Dependencies)

1. Run `streamlit run app.py` and confirm all six pages appear in the sidebar in order.
2. On **Dashboard**, verify KPIs read 12 patients, 18 assessments, 6 Low, 5 Moderate, 7 High, and 5 emergency alerts.
3. On **Patient Registration**, register a fictional patient and confirm the next ID changes from `P013` to `P014`.
4. On **New Assessment**, submit a baseline assessment (Low) and confirm the notice explains Low does not mean medically safe.
5. On **New Assessment**, select a warning symptom such as `"Chest pain or pressure"` and confirm the crimson emergency alert banner displays.
6. On **Patient Records**, search by name, inspect history, update a patient name, and confirm the success banner remains visible after reload.
7. On **Analytics**, filter by Priority, Gender, and Age Range and verify all five charts update and CSV downloads work.
8. On **About the Project**, confirm rules match `RiskAnalyzer.DEFAULT_RULES` and safety disclaimers are visible.
