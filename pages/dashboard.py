import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from modules.data_analysis import DataAnalysis
from modules.patient_manager import PatientManager


def render_kpi(label, value, subtitle="", tone="accent"):
    tone_class = f" kpi-value-{tone}" if tone in {"low", "moderate", "high"} else ""
    st.markdown(
        f"""
        <div class="kpi-card kpi-card-{tone}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value{tone_class}">{value}</div>
            <div class="kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render():
    st.markdown(
        """
        <div class="triage-header">
            <h1>Dashboard</h1>
            <p>Summary of fictional patient records and rule based demonstration assessments.</p>
        </div>
        <div class="disclaimer-banner">
            <strong>Notice:</strong> Assessment priority labels (Low, Moderate, High) are
            generated from educational demonstration rules and are not medical diagnoses.
            A Low priority result does not mean a patient is medically safe.
        </div>
        """,
        unsafe_allow_html=True,
    )

    manager = PatientManager()
    analyzer = DataAnalysis()
    metrics = analyzer.get_summary_metrics()

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        avg_age = (
            f"Avg age: {metrics['average_age']:.1f} yrs"
            if metrics["average_age"] is not None
            else "No records"
        )
        render_kpi("Total Patients", metrics["total_patients"], avg_age)
    with col2:
        emergency_note = f"Emergency alerts: {metrics['emergency_count']}"
        render_kpi("Total Assessments", metrics["total_assessments"], emergency_note)
    with col3:
        render_kpi("Low Priority", metrics["low_count"], "Demo rule tier", tone="low")
    with col4:
        render_kpi(
            "Moderate Priority",
            metrics["moderate_count"],
            "Demo rule tier",
            tone="moderate",
        )
    with col5:
        render_kpi("High Priority", metrics["high_count"], "Demo rule tier", tone="high")

    st.markdown("#### Visual Overview")
    chart_left, chart_right = st.columns(2)
    with chart_left:
        fig_priority = analyzer.create_priority_chart()
        st.pyplot(fig_priority)
        plt.close(fig_priority)
    with chart_right:
        fig_vitals = analyzer.create_vitals_scatter_chart()
        st.pyplot(fig_vitals)
        plt.close(fig_vitals)

    st.markdown("#### Recent Patient Assessments")
    recent_rows = manager.get_recent_assessments(limit=10)
    if not recent_rows:
        st.info(
            "No assessments have been recorded yet. Register a patient and run a "
            "new assessment to populate this dashboard."
        )
        return

    recent_df = pd.DataFrame(recent_rows).rename(
        columns={
            "assessment_id": "Assessment ID",
            "patient_id": "Patient ID",
            "patient_name": "Patient Name",
            "age": "Age",
            "gender": "Gender",
            "temperature_c": "Temp (C)",
            "blood_pressure": "BP (mmHg)",
            "heart_rate": "Heart Rate (bpm)",
            "risk_score": "Risk Score",
            "priority": "Priority",
            "emergency_alert": "Emergency Alert",
            "assessment_date": "Date",
        }
    )
    st.dataframe(recent_df, hide_index=True)


render()
