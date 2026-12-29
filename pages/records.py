import html

import pandas as pd
import streamlit as st

from modules.patient import Patient
from modules.patient_manager import PatientManager
from ui_helpers import (
    priority_pill_html,
    render_header,
    render_kpi,
    render_priority_bar,
    render_section_title,
)

SORT_LABELS = {
    "score_desc": "Risk Points (Highest First)",
    "score_asc": "Risk Points (Lowest First)",
    "priority": "Priority Queue (Alerts First)",
    "newest_assessment": "Latest Assessment (Newest First)",
    "patient_id": "Patient ID (A to Z)",
    "name": "Patient Name (A to Z)",
    "age_desc": "Age (Oldest First)",
    "age_asc": "Age (Youngest First)",
}


def format_patient_option(row):
    score_part = f"{row['latest_score']} pts" if row["latest_score"] is not None else "No pts"
    priority = row["latest_priority"]
    if row["has_emergency_alert"]:
        return f"{row['patient_id']} | {row['name']} ({score_part}, {priority}, Emergency Alert)"
    return f"{row['patient_id']} | {row['name']} ({score_part}, {priority})"


def render():
    render_header(
        title="Patient Records",
        subtitle="Filter and rank registered patients by risk points, priority tier, demographics, and alert status.",
        eyebrow="Queue and History",
    )

    update_notice = st.session_state.pop("record_update_message", None)
    if update_notice:
        st.success(update_notice)

    manager = PatientManager()
    all_patients = manager.load_patients()
    if not all_patients:
        st.info("No patients are currently registered.")
        return

    patients_by_id = {p.patient_id.lower(): p for p in all_patients}
    available_genders = sorted({p.gender for p in all_patients})
    min_age = min(p.age for p in all_patients)
    max_age = max(p.age for p in all_patients)
    score_bounds = manager.get_score_bounds()

    with st.container(border=True):
        st.markdown("**Filter and Points Toolbar**")
        r1c1, r1c2, r1c3 = st.columns([2, 2, 1.7])
        with r1c1:
            search_query = st.text_input(
                "Search by Patient ID or Name",
                placeholder="Example: P001 or Sara",
            )
        with r1c2:
            selected_priorities = st.multiselect(
                "Latest Priority",
                options=list(PatientManager.PRIORITY_ORDER),
                default=list(PatientManager.PRIORITY_ORDER),
            )
        with r1c3:
            sort_by = st.selectbox(
                "Sort By",
                options=list(PatientManager.SORT_OPTIONS),
                format_func=lambda key: SORT_LABELS[key],
            )

        r2c1, r2c2, r2c3, r2c4 = st.columns([1.8, 1.5, 1.4, 1.1])
        with r2c1:
            if score_bounds is None:
                active_score_range = None
                st.caption("Risk points: no assessments saved yet")
            else:
                min_score, max_score = score_bounds
                if min_score == max_score:
                    active_score_range = None
                    st.caption(f"Risk points: {min_score} pts (single score)")
                else:
                    picked_scores = st.slider(
                        "Risk Points Range",
                        min_value=min_score,
                        max_value=max_score,
                        value=(min_score, max_score),
                    )
                    # Keep unassessed patients visible while the full range is selected.
                    active_score_range = (
                        None if picked_scores == (min_score, max_score) else picked_scores
                    )
        with r2c2:
            if min_age == max_age:
                age_range = (min_age, max_age)
                st.caption(f"Age: {min_age} yrs")
            else:
                age_range = st.slider(
                    "Age Range",
                    min_value=min_age,
                    max_value=max_age,
                    value=(min_age, max_age),
                )
        with r2c3:
            selected_genders = st.multiselect(
                "Gender",
                options=available_genders,
                default=available_genders,
            )
        with r2c4:
            st.write("")
            emergency_only = st.checkbox("Alerts only", value=False)

    summaries = manager.get_patient_summaries(
        query=search_query,
        priorities=selected_priorities,
        genders=selected_genders,
        age_range=age_range,
        score_range=active_score_range,
        emergency_only=emergency_only,
        sort_by=sort_by,
    )

    if not summaries:
        st.info("No matching patient records found for the current filters.")
        return

    high_count = sum(1 for r in summaries if r["latest_priority"] == "High")
    emergency_count = sum(1 for r in summaries if r["has_emergency_alert"])
    moderate_count = sum(1 for r in summaries if r["latest_priority"] == "Moderate")
    low_count = sum(1 for r in summaries if r["latest_priority"] == "Low")
    unassessed_count = sum(1 for r in summaries if r["latest_priority"] == "Unassessed")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi("High Priority", high_count, f"Emergency alerts: {emergency_count}", tone="high")
    with k2:
        render_kpi("Moderate", moderate_count, "3 to 5 demo pts", tone="moderate")
    with k3:
        render_kpi("Low Priority", low_count, "0 to 2 demo pts", tone="low")
    with k4:
        render_kpi("Unassessed", unassessed_count, "No assessments yet", tone="neutral")

    render_priority_bar(
        {
            "High": high_count,
            "Moderate": moderate_count,
            "Low": low_count,
            "Unassessed": unassessed_count,
        },
        title="Filtered Queue Mix",
    )

    patients_df = pd.DataFrame(
        [
            {
                "Patient ID": row["patient_id"],
                "Name": row["name"],
                "Age": row["age"],
                "Gender": row["gender"],
                "Points": row["latest_score"],
                "Latest Priority": row["latest_priority"],
                "Emergency Alert": row["emergency_alert"],
                "Assessments": row["assessment_count"],
                "Latest Assessment": row["latest_date"] or "None",
                "Registered At": row["created_at"],
            }
            for row in summaries
        ]
    )
    patients_df["Points"] = pd.array(
        [row["latest_score"] for row in summaries],
        dtype="Int64",
    )

    head_left, head_right = st.columns([3, 1.2])
    with head_left:
        render_section_title(
            f"Matching Patients ({len(summaries)})",
            f"Sorted by {SORT_LABELS[sort_by]}",
        )
    with head_right:
        st.write("")
        st.download_button(
            label="Download Filtered CSV",
            data=patients_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_patient_records.csv",
            mime="text/csv",
        )

    with st.container(border=True):
        st.dataframe(
            patients_df,
            hide_index=True,
            column_config={
                "Age": st.column_config.NumberColumn(format="%d"),
                "Points": st.column_config.NumberColumn(format="%d"),
                "Assessments": st.column_config.NumberColumn(format="%d"),
            },
        )

    render_section_title(
        "Patient Detail and History",
        "Inspect individual assessments filtered by points or priority, or update patient details.",
    )
    patient_options = {format_patient_option(row): row for row in summaries}
    selected_key = st.selectbox(
        "Select Patient to View History or Update",
        options=list(patient_options.keys()),
    )
    selected_summary = patient_options[selected_key]
    selected_patient = patients_by_id.get(selected_summary["patient_id"].lower())
    if selected_patient is None:
        st.error("Selected patient record could not be loaded.")
        return

    safe_name = html.escape(selected_patient.name)
    safe_id = html.escape(selected_patient.patient_id)
    safe_gender = html.escape(selected_patient.gender)
    priority_pill = priority_pill_html(selected_summary["latest_priority"])
    alert_pill = (
        " " + priority_pill_html("Emergency Alert", tone="high")
        if selected_summary["has_emergency_alert"]
        else ""
    )
    score_text = (
        f"{selected_summary['latest_score']} pts"
        if selected_summary["latest_score"] is not None
        else "N/A"
    )
    st.markdown(
        f"""
        <div class="m3-result-card" style="padding:0.95rem 1.2rem;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.6rem;">
                <div>
                    <span class="m3-id-pill">{safe_id}</span>
                    <strong style="font-size:1.08rem; color:#0F172A; margin-inline-start:0.5rem;">{safe_name}</strong>
                    <div style="color:#526277; font-size:0.86rem; margin-block-start:0.35rem;">
                        Age: <span class="mono-num">{selected_patient.age}</span> |
                        Gender: {safe_gender} |
                        Latest: <span class="mono-num">{score_text}</span> |
                        Assessments: <span class="mono-num">{selected_summary['assessment_count']}</span>
                    </div>
                </div>
                <div>{priority_pill}{alert_pill}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_history, col_update = st.columns([1.6, 1.0])

    with col_history:
        st.markdown(f"**Assessment History: {selected_patient.patient_id}**")
        history = manager.get_patient_history(selected_patient.patient_id)
        if not history:
            st.info("No assessments recorded for this patient yet.")
        else:
            hc1, hc2, hc3 = st.columns([1.1, 1.3, 1.2])
            with hc1:
                history_priority = st.selectbox(
                    "History Priority",
                    options=["All", "High", "Moderate", "Low"],
                    key=f"history_priority_{selected_patient.patient_id}",
                )
            with hc2:
                h_scores = [item.risk_score for item in history]
                h_min, h_max = min(h_scores), max(h_scores)
                if h_min == h_max:
                    h_score_range = (h_min, h_max)
                    st.caption(f"Points: {h_min} pts")
                else:
                    h_score_range = st.slider(
                        "History Points",
                        min_value=h_min,
                        max_value=h_max,
                        value=(h_min, h_max),
                        key=f"history_points_{selected_patient.patient_id}",
                    )
            with hc3:
                history_sort = st.selectbox(
                    "Sort History",
                    options=["Newest First", "Highest Points", "Lowest Points"],
                    key=f"history_sort_{selected_patient.patient_id}",
                )

            filtered_history = [
                item
                for item in history
                if (history_priority == "All" or item.priority == history_priority)
                and h_score_range[0] <= item.risk_score <= h_score_range[1]
            ]
            if history_sort == "Highest Points":
                filtered_history.sort(
                    key=lambda item: (item.risk_score, item.assessment_date, item.assessment_id),
                    reverse=True,
                )
            elif history_sort == "Lowest Points":
                filtered_history.sort(
                    key=lambda item: (item.risk_score, item.assessment_date, item.assessment_id)
                )

            if not filtered_history:
                st.info("No assessments match the selected history filters.")
            else:
                history_df = pd.DataFrame(
                    [
                        {
                            "Assessment ID": item.assessment_id,
                            "Date": item.assessment_date,
                            "Temp (C)": item.temperature_c,
                            "BP (mmHg)": f"{item.systolic_bp}/{item.diastolic_bp}",
                            "Heart Rate": item.heart_rate,
                            "Points": item.risk_score,
                            "Priority": item.priority,
                            "Emergency Alert": "Yes" if item.has_emergency_alert() else "No",
                            "Symptoms": ", ".join(item.symptoms),
                            "Reasons": " | ".join(item.reasons),
                        }
                        for item in filtered_history
                    ]
                )
                with st.container(border=True):
                    st.dataframe(
                        history_df,
                        hide_index=True,
                        column_config={
                            "Temp (C)": st.column_config.NumberColumn(format="%.1f"),
                            "Heart Rate": st.column_config.NumberColumn(format="%d"),
                            "Points": st.column_config.NumberColumn(format="%d"),
                        },
                    )

                st.download_button(
                    label="Download Patient History CSV",
                    data=history_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"{selected_patient.patient_id}_history.csv",
                    mime="text/csv",
                )

    with col_update:
        st.markdown("**Update Patient Details**")
        with st.form(f"update_patient_{selected_patient.patient_id}"):
            new_name = st.text_input("Full Name", value=selected_patient.name)
            new_age = st.number_input(
                "Age (years)",
                min_value=0,
                max_value=120,
                value=int(selected_patient.age),
                step=1,
            )
            gender_options = list(Patient.VALID_GENDERS)
            default_gender_idx = (
                gender_options.index(selected_patient.gender)
                if selected_patient.gender in gender_options
                else 0
            )
            new_gender = st.selectbox(
                "Gender",
                options=gender_options,
                index=default_gender_idx,
            )
            update_submitted = st.form_submit_button("Save Changes", type="primary")

        if update_submitted:
            try:
                updated = manager.update_patient(
                    patient_id=selected_patient.patient_id,
                    name=new_name,
                    age=int(new_age),
                    gender=new_gender,
                )
                st.session_state["record_update_message"] = (
                    f"Updated record for {updated.patient_id} ({updated.name})."
                )
                st.rerun()
            except ValueError as err:
                st.error(str(err))


render()
