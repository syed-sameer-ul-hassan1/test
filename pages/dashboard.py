import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from modules.data_analysis import DataAnalysis
from modules.patient_manager import PatientManager
from ui_helpers import render_header, render_kpi, render_notice


def render():
    render_header(
        title="Dashboard",
        subtitle="Summary of registered patients, risk scores, and recent assessments.",
    )
    render_notice(
        "Notice",
        "Priority tiers (Low, Moderate, High) and risk points come from educational "
        "demonstration rules only. They are not medical diagnoses, and a Low result "
        "does not mean a patient is medically safe.",
    )

    manager = PatientManager()
    analyzer = DataAnalysis()
    metrics = analyzer.get_summary_metrics()
    total_a = metrics["total_assessments"]

    def share_text(count, fallback):
        if total_a <= 0:
            return fallback
        return f"{count / total_a * 100:.0f}% of assessments"

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        avg_age = (
            f"Avg age {metrics['average_age']:.1f} yrs"
            if metrics["average_age"] is not None
            else "No records"
        )
        render_kpi("Total patients", metrics["total_patients"], avg_age)
    with c2:
        avg_pts = (
            f"Avg {metrics['average_risk_score']:.1f} pts, {metrics['emergency_count']} alerts"
            if metrics["average_risk_score"] is not None
            else f"{metrics['emergency_count']} alerts"
        )
        render_kpi("Assessments", total_a, avg_pts)
    with c3:
        render_kpi("Low (0 to 2 pts)", metrics["low_count"], share_text(metrics["low_count"], "No assessments"), tone="low")
    with c4:
        render_kpi("Moderate (3 to 5 pts)", metrics["moderate_count"], share_text(metrics["moderate_count"], "No assessments"), tone="moderate")
    with c5:
        render_kpi("High (6+ or alert)", metrics["high_count"], share_text(metrics["high_count"], "No assessments"), tone="high")

    st.subheader("Overview charts")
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

    st.subheader("Assessments by risk points")
    all_rows = manager.get_recent_assessments(limit=None)
    if not all_rows:
        st.info(
            "No assessments recorded yet. Register a patient and run a new "
            "assessment to populate this table."
        )
        return

    scores = [row["risk_score"] for row in all_rows]
    min_score, max_score = min(scores), max(scores)

    f_col1, f_col2, f_col3 = st.columns([1.0, 1.0, 1.6])
    if min_score == max_score:
        min_pts = max_pts = min_score
        with f_col1:
            st.caption(f"Points: {min_score} (single score)")
    else:
        with f_col1:
            min_pts = st.number_input(
                "Min points",
                min_value=min_score,
                max_value=max_score,
                value=min_score,
                step=1,
                key="dashboard_min_pts",
            )
        with f_col2:
            max_pts = st.number_input(
                "Max points",
                min_value=min_score,
                max_value=max_score,
                value=max_score,
                step=1,
                key="dashboard_max_pts",
            )
    with f_col3:
        sort_mode = st.selectbox(
            "Sort by",
            options=["Highest points first", "Lowest points first", "Latest date first"],
            key="dashboard_sort_mode",
        )

    if min_pts > max_pts:
        st.warning("Min points cannot be greater than max points.")
        return

    filtered_rows = [
        row
        for row in all_rows
        if int(min_pts) <= row["risk_score"] <= int(max_pts)
    ]
    if sort_mode == "Highest points first":
        filtered_rows.sort(
            key=lambda r: (
                r["risk_score"],
                r["emergency_alert"] == "Yes",
                r["assessment_date"],
                r["assessment_id"],
            ),
            reverse=True,
        )
    elif sort_mode == "Lowest points first":
        filtered_rows.sort(
            key=lambda r: (r["risk_score"], r["assessment_date"], r["assessment_id"])
        )

    if not filtered_rows:
        st.info("No assessments match the selected points range.")
        return

    display_df = pd.DataFrame(filtered_rows[:12]).rename(
        columns={
            "assessment_id": "Assessment ID",
            "patient_id": "Patient ID",
            "patient_name": "Patient name",
            "age": "Age",
            "gender": "Gender",
            "temperature_c": "Temp (C)",
            "blood_pressure": "BP (mmHg)",
            "heart_rate": "Heart rate",
            "risk_score": "Points",
            "priority": "Priority",
            "emergency_alert": "Alert",
            "assessment_date": "Date",
        }
    )
    display_df.insert(0, "Rank", range(1, len(display_df) + 1))
    st.dataframe(
        display_df,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn(format="%d"),
            "Age": st.column_config.NumberColumn(format="%d"),
            "Temp (C)": st.column_config.NumberColumn(format="%.1f"),
            "Heart rate": st.column_config.NumberColumn(format="%d"),
            "Points": st.column_config.NumberColumn(format="%d"),
        },
    )
    if len(filtered_rows) > 12:
        st.caption(f"Showing top 12 of {len(filtered_rows)} matching assessments.")


render()
