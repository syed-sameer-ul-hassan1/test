import pandas as pd
import streamlit as st

from modules.risk_analyzer import RiskAnalyzer
from ui_helpers import render_header, render_kpi, render_section_title


def render():
    render_header(
        title="About the Project",
        subtitle="Architecture, live point scoring rules, safety boundaries, and team division.",
        eyebrow="Documentation",
    )

    with st.container(border=True):
        st.markdown("**Project Overview**")
        st.write(
            "Smart Patient Triage and Health Risk Assessment Dashboard is a university "
            "semester prototype built with Python, Object Oriented Programming, Pandas, "
            "NumPy, Matplotlib, Seaborn, CSV file handling, and Streamlit. It collects "
            "basic fictional patient information, vital signs, and symptoms, then applies "
            "predefined rules to calculate risk points and classify each entry into Low, "
            "Moderate, or High priority."
        )

    render_section_title("Medical Safety and Data Privacy")
    st.markdown(
        """
        <div class="m3-banner" role="note">
            <ul style="margin:0; padding-inline-start:1.2rem;">
                <li>This application is an educational prototype, not a medical device or diagnostic system.</li>
                <li>It does not recommend medications, dosages, or treatments.</li>
                <li>All thresholds and symptom weights below are demonstration rules, not clinically validated standards.</li>
                <li>A Low priority result never means a person is medically safe.</li>
                <li>Warning symptoms trigger a prominent emergency notice advising immediate professional emergency care.</li>
                <li>Use fictional patient records only. Do not store real personal or sensitive medical data.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    analyzer = RiskAnalyzer()
    rules = analyzer.get_configured_rules()
    thresholds = rules["thresholds"]

    render_section_title("Configured Point Rules", analyzer.RULE_NOTICE)
    t1, t2, t3 = st.columns(3)
    with t1:
        render_kpi("Low Priority Tier", f"0 to {thresholds['moderate_score'] - 1} pts", "Demonstration score range", tone="low")
    with t2:
        render_kpi("Moderate Tier", f"{thresholds['moderate_score']} to {thresholds['high_score'] - 1} pts", "Demonstration score range", tone="moderate")
    with t3:
        render_kpi("High Priority Tier", f"{thresholds['high_score']}+ pts", "Or any emergency warning", tone="high")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Emergency Warning Symptoms**")
        emergency_df = pd.DataFrame(
            [
                {"Symptom": name, "Demo Weight": f"+{weight} (forces High)"}
                for name, weight in rules["emergency_symptoms"].items()
            ]
        )
        with st.container(border=True):
            st.dataframe(emergency_df, hide_index=True)

    with col2:
        st.markdown("**Standard Configured Symptoms**")
        standard_df = pd.DataFrame(
            [
                {"Symptom": name, "Demo Weight": f"+{weight}"}
                for name, weight in rules["standard_symptoms"].items()
            ]
        )
        with st.container(border=True):
            st.dataframe(standard_df, hide_index=True)

    temp = rules["temperature_c"]
    bp = rules["blood_pressure"]
    hr = rules["heart_rate"]
    age_rule = rules["age_caution"]
    vital_rules_df = pd.DataFrame(
        [
            {
                "Input": "Body Temperature (C)",
                "Baseline Range": f"{temp['mild_low_max']} to {temp['normal_max']}",
                "Emergency Trigger": f"Below {temp['very_low_max']} or above {temp['high_max']}",
            },
            {
                "Input": "Blood Pressure (mmHg)",
                "Baseline Range": f"{bp['low_systolic']}/{bp['low_diastolic']} to {bp['borderline_systolic'] - 1}/{bp['borderline_diastolic'] - 1}",
                "Emergency Trigger": f"Systolic below {bp['low_systolic']}, or >= {bp['very_high_systolic']}/{bp['very_high_diastolic']}",
            },
            {
                "Input": "Heart Rate (bpm)",
                "Baseline Range": f"{hr['mild_low']} to {hr['normal_max']}",
                "Emergency Trigger": f"Below {hr['critical_low']} or above {hr['critical_high']}",
            },
            {
                "Input": "Age Caution Modifier",
                "Baseline Range": f"{age_rule['young_threshold']} to {age_rule['older_threshold'] - 1}",
                "Emergency Trigger": f"Adds +{age_rule['score']} caution point under {age_rule['young_threshold']} or {age_rule['older_threshold']}+",
            },
        ]
    )
    st.markdown("**Vital Sign Demonstration Thresholds**")
    with st.container(border=True):
        st.dataframe(vital_rules_df, hide_index=True)

    render_section_title("Object Oriented Architecture")
    oop_df = pd.DataFrame(
        [
            {"Class": "Patient", "File": "modules/patient.py", "Responsibility": "Stores and validates patient details and serialization."},
            {"Class": "Assessment", "File": "modules/assessment.py", "Responsibility": "Stores vitals, symptoms, score, priority, reasons, alerts, and timestamp."},
            {"Class": "RiskAnalyzer", "File": "modules/risk_analyzer.py", "Responsibility": "Applies configurable demonstration rules and generates Assessment results."},
            {"Class": "PatientManager", "File": "modules/patient_manager.py", "Responsibility": "Handles CSV storage, ID generation, search, priority/points filtering, sorting, updates, and history."},
            {"Class": "DataAnalysis", "File": "modules/data_analysis.py", "Responsibility": "Performs Pandas/NumPy statistics, points filtering, and builds Matplotlib/Seaborn charts."},
        ]
    )
    with st.container(border=True):
        st.dataframe(oop_df, hide_index=True)

    render_section_title("Three Student Team Division")
    team_df = pd.DataFrame(
        [
            {
                "Role": "Student 1: AI Algorithm and OOP Development",
                "Assigned Modules": "modules/patient.py, modules/assessment.py, modules/risk_analyzer.py",
                "Key Deliverables": "Classes, rule engine, warning symptom logic, and engine tests.",
            },
            {
                "Role": "Student 2: Patient Data Management and Analytics",
                "Assigned Modules": "modules/patient_manager.py, modules/data_analysis.py",
                "Key Deliverables": "CSV handling, points/priority filtering, sorting, updates, Pandas/NumPy stats, and charts.",
            },
            {
                "Role": "Student 3: GUI Development and Integration",
                "Assigned Modules": "app.py, ui_helpers.py, pages/dashboard.py, pages/registration.py, pages/assessment.py, pages/records.py, pages/analytics.py, pages/about.py",
                "Key Deliverables": "Material 3 inspired layout, shared UI helpers, floating surfaces, forms, navigation, and integration.",
            },
        ]
    )
    with st.container(border=True):
        st.dataframe(team_df, hide_index=True)


render()
