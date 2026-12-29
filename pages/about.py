import pandas as pd
import streamlit as st

from modules.risk_analyzer import RiskAnalyzer
from ui_helpers import render_header


def render():
    render_header(
        title="About the Project",
        subtitle="Scoring rules, project layout, safety limits, and team roles.",
    )

    st.write(
        "Smart Patient Triage is a university semester prototype built with Python, "
        "object oriented programming, Pandas, NumPy, Matplotlib, Seaborn, CSV storage, "
        "and Streamlit. It takes fictional patient details, vital signs, and symptoms, "
        "calculates rule based risk points, and assigns Low, Moderate, or High priority."
    )

    st.subheader("Safety and privacy")
    st.markdown(
        """
        <div class="inline-notice" role="note">
            <ul style="margin:0; padding-inline-start:1.2rem;">
                <li>Educational prototype only, not a medical device or diagnostic tool.</li>
                <li>Does not recommend medications, dosages, or treatments.</li>
                <li>Thresholds and symptom weights are demo rules, not clinical standards.</li>
                <li>A Low result never means a person is medically safe.</li>
                <li>Warning symptoms trigger an emergency banner advising immediate care.</li>
                <li>Use fictional patient records only.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    analyzer = RiskAnalyzer()
    rules = analyzer.get_configured_rules()
    thresholds = rules["thresholds"]

    st.subheader("Scoring rules")
    st.caption(analyzer.RULE_NOTICE)
    st.write(
        f"Tiers: Low (0 to {thresholds['moderate_score'] - 1} pts), "
        f"Moderate ({thresholds['moderate_score']} to {thresholds['high_score'] - 1} pts), "
        f"High ({thresholds['high_score']}+ pts, or any emergency alert)."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Warning symptoms**")
        emergency_df = pd.DataFrame(
            [
                {"Symptom": name, "Points": f"+{weight} (forces High)"}
                for name, weight in rules["emergency_symptoms"].items()
            ]
        )
        st.dataframe(emergency_df, hide_index=True)

    with col2:
        st.markdown("**Standard symptoms**")
        standard_df = pd.DataFrame(
            [
                {"Symptom": name, "Points": f"+{weight}"}
                for name, weight in rules["standard_symptoms"].items()
            ]
        )
        st.dataframe(standard_df, hide_index=True)

    temp = rules["temperature_c"]
    bp = rules["blood_pressure"]
    hr = rules["heart_rate"]
    age_rule = rules["age_caution"]
    vital_rules_df = pd.DataFrame(
        [
            {
                "Input": "Body temperature (C)",
                "Baseline": f"{temp['mild_low_max']} to {temp['normal_max']}",
                "Emergency trigger": f"Below {temp['very_low_max']} or above {temp['high_max']}",
            },
            {
                "Input": "Blood pressure (mmHg)",
                "Baseline": f"{bp['low_systolic']}/{bp['low_diastolic']} to {bp['borderline_systolic'] - 1}/{bp['borderline_diastolic'] - 1}",
                "Emergency trigger": f"Systolic below {bp['low_systolic']}, or >= {bp['very_high_systolic']}/{bp['very_high_diastolic']}",
            },
            {
                "Input": "Heart rate (bpm)",
                "Baseline": f"{hr['mild_low']} to {hr['normal_max']}",
                "Emergency trigger": f"Below {hr['critical_low']} or above {hr['critical_high']}",
            },
            {
                "Input": "Age modifier",
                "Baseline": f"{age_rule['young_threshold']} to {age_rule['older_threshold'] - 1}",
                "Emergency trigger": f"+{age_rule['score']} pt under {age_rule['young_threshold']} or {age_rule['older_threshold']}+",
            },
        ]
    )
    st.markdown("**Vital sign thresholds**")
    st.dataframe(vital_rules_df, hide_index=True)

    st.subheader("Architecture")
    oop_df = pd.DataFrame(
        [
            {"Class": "Patient", "File": "modules/patient.py", "Responsibility": "Stores and validates patient details and serialization."},
            {"Class": "Assessment", "File": "modules/assessment.py", "Responsibility": "Stores vitals, symptoms, points, priority, reasons, alerts, and date."},
            {"Class": "RiskAnalyzer", "File": "modules/risk_analyzer.py", "Responsibility": "Runs demonstration rules and builds Assessment objects."},
            {"Class": "PatientManager", "File": "modules/patient_manager.py", "Responsibility": "CSV storage, IDs, search, points/priority filtering, sorting, updates, and history."},
            {"Class": "DataAnalysis", "File": "modules/data_analysis.py", "Responsibility": "Pandas/NumPy stats, points filtering, and Matplotlib/Seaborn charts."},
        ]
    )
    st.dataframe(oop_df, hide_index=True)

    st.subheader("Team roles")
    team_df = pd.DataFrame(
        [
            {
                "Role": "Student 1: Algorithm and OOP",
                "Files": "modules/patient.py, modules/assessment.py, modules/risk_analyzer.py",
                "Deliverables": "Domain classes, rule engine, alert logic, and tests.",
            },
            {
                "Role": "Student 2: Data and analytics",
                "Files": "modules/patient_manager.py, modules/data_analysis.py",
                "Deliverables": "CSV persistence, points filtering, ranking, stats, and charts.",
            },
            {
                "Role": "Student 3: UI and integration",
                "Files": "app.py, ui_helpers.py, pages/*.py",
                "Deliverables": "Streamlit layout, forms, navigation, and integration.",
            },
        ]
    )
    st.dataframe(team_df, hide_index=True)


render()
