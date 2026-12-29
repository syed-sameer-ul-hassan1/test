import html

import pandas as pd
import streamlit as st

from modules.patient import Patient
from modules.patient_manager import PatientManager
from ui_helpers import acuity_class, priority_pill_html, render_header, render_kpi

SORT_LABELS = {
    "score_desc": "Highest risk points first",
    "score_asc": "Lowest risk points first",
    "priority": "Priority queue (alerts first)",
    "newest_assessment": "Latest assessment date",
    "patient_id": "Patient ID (A to Z)",
    "name": "Patient name (A to Z)",
    "age_desc": "Age (oldest first)",
    "age_asc": "Age (youngest first)",
}


def format_patient_option(row):
    score_part = f"{row['latest_score']} pts" if row["latest_score"] is not None else "no pts"
    priority = row["latest_priority"]
    if row["has_emergency_alert"]:
        return f"{row['patient_id']} | {row['name']} ({score_part}, {priority}, alert)"
    return f"{row['patient_id']} | {row['name']} ({score_part}, {priority})"


def render():
    render_header(
        title="Patient Records",
        subtitle="Filter patients by risk points, inspect history, and edit details.",
    )

    update_notice = st.session_state.pop("record_update_message", None)
    if update_notice:
        st.success(update_notice)

    manager = PatientManager()
    all_patients = manager.load_patients()
    if not all_patients:
        st.info("No patients registered yet.")
        return

    patients_by_id = {p.patient_id.lower(): p for p in all_patients}
    available_genders = sorted({p.gender for p in all_patients})
    min_age = min(p.age for p in all_patients)
    max_age = max(p.age for p in all_patients)
    score_bounds = manager.get_score_bounds()

    with st.container(border=True):
        search_query = st.text_input(
            "Search by patient ID or name",
            placeholder="P001 or Sara",
        )
        r1c1, r1c2, r1c3, r1c4 = st.columns([1.8, 1.8, 1.0, 1.0], vertical_alignment="bottom")
        with r1c1:
            selected_priorities = st.multiselect(
                "Latest priority",
                options=list(PatientManager.PRIORITY_ORDER),
                default=list(PatientManager.PRIORITY_ORDER),
            )
        with r1c2:
            sort_by = st.selectbox(
                "Sort by",
                options=list(PatientManager.SORT_OPTIONS),
                format_func=lambda key: SORT_LABELS[key],
            )
        if score_bounds is None:
            active_score_range = None
            with r1c3:
                st.caption("Points: none yet")
        else:
            min_score, max_score = score_bounds
            if min_score == max_score:
                active_score_range = None
                with r1c3:
                    st.caption(f"Points: {min_score}")
            else:
                with r1c3:
                    min_pts = st.number_input(
                        "Min points",
                        min_value=min_score,
                        max_value=max_score,
                        value=min_score,
                        step=1,
                        key="records_min_pts",
                    )
                with r1c4:
                    max_pts = st.number_input(
                        "Max points",
                        min_value=min_score,
                        max_value=max_score,
                        value=max_score,
                        step=1,
                        key="records_max_pts",
                    )
                picked_scores = (int(min_pts), int(max_pts))
                active_score_range = (
                    None if picked_scores == (min_score, max_score) else picked_scores
                )

        r2c1, r2c2, r2c3 = st.columns([2.0, 1.8, 1.0], vertical_alignment="bottom")
        with r2c1:
            if min_age == max_age:
                age_range = (min_age, max_age)
                st.caption(f"Age: {min_age} yrs")
            else:
                age_range = st.slider(
                    "Age range",
                    min_value=min_age,
                    max_value=max_age,
                    value=(min_age, max_age),
                )
        with r2c2:
            selected_genders = st.multiselect(
                "Gender",
                options=available_genders,
                default=available_genders,
            )
        with r2c3:
            emergency_only = st.checkbox("Alerts only", value=False)

    if active_score_range is not None and active_score_range[0] > active_score_range[1]:
        st.warning("Min points cannot be greater than max points.")
        return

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
        st.info("No patients match the current filters.")
        return

    high_count = sum(1 for r in summaries if r["latest_priority"] == "High")
    emergency_count = sum(1 for r in summaries if r["has_emergency_alert"])
    moderate_count = sum(1 for r in summaries if r["latest_priority"] == "Moderate")
    low_count = sum(1 for r in summaries if r["latest_priority"] == "Low")
    unassessed_count = sum(1 for r in summaries if r["latest_priority"] == "Unassessed")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi("High", high_count, f"{emergency_count} emergency alerts", tone="high")
    with k2:
        render_kpi("Moderate", moderate_count, "3 to 5 pts", tone="moderate")
    with k3:
        render_kpi("Low", low_count, "0 to 2 pts", tone="low")
    with k4:
        render_kpi("Unassessed", unassessed_count, "No saved assessments")

    patients_df = pd.DataFrame(
        [
            {
                "Rank": idx,
                "Patient ID": row["patient_id"],
                "Name": row["name"],
                "Priority": row["latest_priority"],
                "Points": row["latest_score"],
                "Alert": row["emergency_alert"],
                "Age": row["age"],
                "Gender": row["gender"],
                "Assessments": row["assessment_count"],
                "Latest date": row["latest_date"] or "None",
                "Registered": row["created_at"],
            }
            for idx, row in enumerate(summaries, start=1)
        ]
    )
    patients_df["Points"] = pd.array(
        [row["latest_score"] for row in summaries],
        dtype="Int64",
    )

    head_left, head_right = st.columns([3, 1.1], vertical_alignment="bottom")
    with head_left:
        st.subheader(f"Patients ({len(summaries)})")
        st.caption(f"Ordered by: {SORT_LABELS[sort_by]}")
    with head_right:
        st.download_button(
            label="Export CSV",
            data=patients_df.to_csv(index=False).encode("utf-8"),
            file_name="filtered_patient_records.csv",
            mime="text/csv",
        )

    st.dataframe(
        patients_df,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn(format="%d"),
            "Age": st.column_config.NumberColumn(format="%d"),
            "Points": st.column_config.NumberColumn(format="%d pts"),
            "Assessments": st.column_config.NumberColumn(format="%d"),
        },
    )

    st.subheader("Patient detail")
    patient_options = {format_patient_option(row): row for row in summaries}
    selected_key = st.selectbox(
        "Select patient",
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
        " " + priority_pill_html("Emergency alert", tone="high")
        if selected_summary["has_emergency_alert"]
        else ""
    )
    score_text = (
        f"{selected_summary['latest_score']} pts"
        if selected_summary["latest_score"] is not None
        else "N/A"
    )
    strip_cls = acuity_class(selected_summary["latest_priority"])
    st.markdown(
        f"""
        <div class="result-sheet {strip_cls}" style="padding:0.9rem 1.15rem;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <strong style="font-size:1.05rem; color:#1F1F1F;">{safe_name}</strong>
                    <span class="mono-num" style="color:#5F6368; font-size:0.9rem;"> ({safe_id})</span>
                    <div style="color:#444746; font-size:0.84rem; margin-block-start:0.2rem;">
                        Age <span class="mono-num">{selected_patient.age}</span> |
                        {safe_gender} |
                        Latest <span class="mono-num">{score_text}</span> |
                        <span class="mono-num">{selected_summary['assessment_count']}</span> assessments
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
        st.markdown(f"**History for {selected_patient.patient_id}**")
        history = manager.get_patient_history(selected_patient.patient_id)
        if not history:
            st.info("No assessments recorded for this patient yet.")
        else:
            hc1, hc2, hc3, hc4 = st.columns([1.0, 0.9, 0.9, 1.2], vertical_alignment="bottom")
            with hc1:
                history_priority = st.selectbox(
                    "Priority",
                    options=["All", "High", "Moderate", "Low"],
                    key=f"history_priority_{selected_patient.patient_id}",
                )
            h_scores = [item.risk_score for item in history]
            h_min, h_max = min(h_scores), max(h_scores)
            if h_min == h_max:
                h_min_pts = h_max_pts = h_min
                with hc2:
                    st.caption(f"Points: {h_min}")
            else:
                with hc2:
                    h_min_pts = st.number_input(
                        "Min pts",
                        min_value=h_min,
                        max_value=h_max,
                        value=h_min,
                        step=1,
                        key=f"history_min_pts_{selected_patient.patient_id}",
                    )
                with hc3:
                    h_max_pts = st.number_input(
                        "Max pts",
                        min_value=h_min,
                        max_value=h_max,
                        value=h_max,
                        step=1,
                        key=f"history_max_pts_{selected_patient.patient_id}",
                    )
            with hc4:
                history_sort = st.selectbox(
                    "Sort history",
                    options=["Highest points", "Lowest points", "Newest first"],
                    key=f"history_sort_{selected_patient.patient_id}",
                )

            if h_min_pts > h_max_pts:
                st.warning("Min pts cannot be greater than max pts.")
                filtered_history = []
            else:
                filtered_history = [
                    item
                    for item in history
                    if (history_priority == "All" or item.priority == history_priority)
                    and int(h_min_pts) <= item.risk_score <= int(h_max_pts)
                ]
                if history_sort == "Highest points":
                    filtered_history.sort(
                        key=lambda item: (item.risk_score, item.assessment_date, item.assessment_id),
                        reverse=True,
                    )
                elif history_sort == "Lowest points":
                    filtered_history.sort(
                        key=lambda item: (item.risk_score, item.assessment_date, item.assessment_id)
                    )

            if h_min_pts <= h_max_pts and not filtered_history:
                st.info("No assessments match these history filters.")
            elif filtered_history:
                history_df = pd.DataFrame(
                    [
                        {
                            "Rank": idx,
                            "Assessment ID": item.assessment_id,
                            "Date": item.assessment_date,
                            "Temp (C)": item.temperature_c,
                            "BP (mmHg)": f"{item.systolic_bp}/{item.diastolic_bp}",
                            "Heart rate": item.heart_rate,
                            "Points": item.risk_score,
                            "Priority": item.priority,
                            "Alert": "Yes" if item.has_emergency_alert() else "No",
                            "Symptoms": ", ".join(item.symptoms),
                            "Reasons": " | ".join(item.reasons),
                        }
                        for idx, item in enumerate(filtered_history, start=1)
                    ]
                )
                st.dataframe(
                    history_df,
                    hide_index=True,
                    column_config={
                        "Rank": st.column_config.NumberColumn(format="%d"),
                        "Temp (C)": st.column_config.NumberColumn(format="%.1f"),
                        "Heart rate": st.column_config.NumberColumn(format="%d"),
                        "Points": st.column_config.NumberColumn(format="%d pts"),
                    },
                )

                st.download_button(
                    label="Export history CSV",
                    data=history_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"{selected_patient.patient_id}_history.csv",
                    mime="text/csv",
                )

    with col_update:
        st.markdown("**Edit patient**")
        with st.form(f"update_patient_{selected_patient.patient_id}"):
            new_name = st.text_input("Full name", value=selected_patient.name)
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
            update_submitted = st.form_submit_button("Save changes", type="primary")

        if update_submitted:
            try:
                updated = manager.update_patient(
                    patient_id=selected_patient.patient_id,
                    name=new_name,
                    age=int(new_age),
                    gender=new_gender,
                )
                st.session_state["record_update_message"] = (
                    f"Updated {updated.patient_id} ({updated.name})."
                )
                st.rerun()
            except ValueError as err:
                st.error(str(err))


render()
