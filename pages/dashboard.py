import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from modules.data_analysis import DataAnalysis
from modules.patient_manager import PatientManager
from ui_helpers import (
    render_header,
    render_kpi,
    render_notice,
    render_priority_bar,
    render_section_title,
)


def render():
    render_header(
        title="Dashboard",
        subtitle="Real time overview of fictional patient records, risk points, and rule based triage tiers.",
        eyebrow="Overview",
    )
    render_notice(
        "Notice",
        "Priority tiers (Low, Moderate, High) and risk points come from educational "
        "demonstration rules only. They are not medical diagnoses, and a Low result "
        "never guarantees a patient is medically safe.",
    )

    manager = PatientManager()
    analyzer = DataAnalysis()
    metrics = analyzer.get_summary_metrics()

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        avg_age = (
            f"Avg age: {metrics['average_age']:.1f} yrs"
            if metrics["average_age"] is not None
            else "No records"
        )
        render_kpi("Total Patients", metrics["total_patients"], avg_age, tone="primary")
    with c2:
        avg_pts = (
            f"Avg {metrics['average_risk_score']:.1f} pts | {metrics['emergency_count']} alerts"
            if metrics["average_risk_score"] is not None
            else f"Emergency alerts: {metrics['emergency_count']}"
        )
        render_kpi("Assessments", metrics["total_assessments"], avg_pts, tone="primary")
    with c3:
        render_kpi("Low Priority", metrics["low_count"], "0 to 2 demo pts", tone="low")
    with c4:
        render_kpi("Moderate", metrics["moderate_count"], "3 to 5 demo pts", tone="moderate")
    with c5:
        render_kpi("High Priority", metrics["high_count"], "6+ pts or alert", tone="high")

    if metrics["total_assessments"] > 0:
        render_priority_bar(
            {
                "High": metrics["high_count"],
                "Moderate": metrics["moderate_count"],
                "Low": metrics["low_count"],
            },
            title="Assessment Priority Mix",
        )

    render_section_title(
        "Visual Overview",
        "Priority distribution and vital sign relationship across saved assessments.",
    )
    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            fig_priority = analyzer.create_priority_chart()
            st.pyplot(fig_priority)
            plt.close(fig_priority)
    with right:
        with st.container(border=True):
            fig_vitals = analyzer.create_vitals_scatter_chart()
            st.pyplot(fig_vitals)
            plt.close(fig_vitals)

    render_section_title(
        "Assessments by Risk Points",
        "Filter and sort saved assessments by demonstration risk points.",
    )
    all_rows = manager.get_recent_assessments(limit=None)
    if not all_rows:
        st.info(
            "No assessments have been recorded yet. Register a patient and run a "
            "new assessment to populate this dashboard."
        )
        return

    scores = [row["risk_score"] for row in all_rows]
    min_score, max_score = min(scores), max(scores)

    with st.container(border=True):
        f_col1, f_col2 = st.columns([2, 1.3])
        with f_col1:
            if min_score == max_score:
                score_range = (min_score, max_score)
                st.caption(f"Risk points: {min_score} pts (single score in dataset)")
            else:
                score_range = st.slider(
                    "Filter by Risk Points",
                    min_value=min_score,
                    max_value=max_score,
                    value=(min_score, max_score),
                    key="dashboard_score_range",
                )
        with f_col2:
            sort_mode = st.selectbox(
                "Sort Assessments By",
                options=["Highest Points First", "Lowest Points First", "Latest Date First"],
                key="dashboard_sort_mode",
            )

    filtered_rows = [
        row
        for row in all_rows
        if score_range[0] <= row["risk_score"] <= score_range[1]
    ]
    if sort_mode == "Highest Points First":
        filtered_rows.sort(
            key=lambda r: (
                r["risk_score"],
                r["emergency_alert"] == "Yes",
                r["assessment_date"],
                r["assessment_id"],
            ),
            reverse=True,
        )
    elif sort_mode == "Lowest Points First":
        filtered_rows.sort(
            key=lambda r: (r["risk_score"], r["assessment_date"], r["assessment_id"])
        )

    if not filtered_rows:
        st.info("No assessments match the selected risk points range.")
        return

    display_df = pd.DataFrame(filtered_rows[:12]).rename(
        columns={
            "assessment_id": "Assessment ID",
            "patient_id": "Patient ID",
            "patient_name": "Patient Name",
            "age": "Age",
            "gender": "Gender",
            "temperature_c": "Temp (C)",
            "blood_pressure": "BP (mmHg)",
            "heart_rate": "Heart Rate (bpm)",
            "risk_score": "Points",
            "priority": "Priority",
            "emergency_alert": "Emergency Alert",
            "assessment_date": "Date",
        }
    )
    with st.container(border=True):
        st.dataframe(
            display_df,
            hide_index=True,
            column_config={
                "Age": st.column_config.NumberColumn(format="%d"),
                "Temp (C)": st.column_config.NumberColumn(format="%.1f"),
                "Heart Rate (bpm)": st.column_config.NumberColumn(format="%d"),
                "Points": st.column_config.NumberColumn(format="%d"),
            },
        )
    if len(filtered_rows) > 12:
        st.caption(f"Showing top 12 of {len(filtered_rows)} matching assessments.")


render()
