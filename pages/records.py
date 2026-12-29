import html

import pandas as pd
import streamlit as st

from modules.patient import Patient
from modules.patient_manager import PatientManager

SORT_LABELS = {
    "priority": "Priority Queue (Highest First)",
    "newest_assessment": "Latest Assessment (Newest First)",
    "patient_id": "Patient ID (A to Z)",
    "name": "Patient Name (A to Z)",
    "age_desc": "Age (Oldest First)",
    "age_asc": "Age (Youngest First)",
}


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


def format_patient_option(row):
    priority = row["latest_priority"]
    if row["has_emergency_alert"]:
        return f"{row['patient_id']} | {row['name']} ({priority}, Emergency Alert)"
    return f"{row['patient_id']} | {row['name']} ({priority})"


def render():
    st.markdown(
        """
        <div class="triage-header">
            <h1>Patient Records</h1>
            <p>Search, filter, and prioritize registered patients, inspect assessment history, and update patient details.</p>
        </div>
        """,
        unsafe_allow_html=True,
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

    row1_col1, row1_col2, row1_col3 = st.columns([2, 2, 1.6])
    with row1_col1:
        search_query = st.text_input(
            "Search by Patient ID or Name",
            placeholder="Example: P001 or Sara",
        )
    with row1_col2:
        selected_priorities = st.multiselect(
            "Latest Priority",
            options=list(PatientManager.PRIORITY_ORDER),
            default=list(PatientManager.PRIORITY_ORDER),
        )
    with row1_col3:
        sort_by = st.selectbox(
            "Sort By",
            options=list(PatientManager.SORT_OPTIONS),
            format_func=lambda key: SORT_LABELS[key],
        )

    row2_col1, row2_col2, row2_col3 = st.columns([2, 2, 1.6])
    with row2_col1:
        selected_genders = st.multiselect(
            "Gender",
            options=available_genders,
            default=available_genders,
        )
    with row2_col2:
        if min_age == max_age:
            age_range = (min_age, max_age)
            st.caption(f"Age filter: {min_age} years (single age in dataset)")
        else:
            age_range = st.slider(
                "Age Range",
                min_value=min_age,
                max_value=max_age,
                value=(min_age, max_age),
            )
    with row2_col3:
        st.write("")
        emergency_only = st.checkbox("Emergency alerts only", value=False)

    summaries = manager.get_patient_summaries(
        query=search_query,
        priorities=selected_priorities,
        genders=selected_genders,
        age_range=age_range,
        emergency_only=emergency_only,
        sort_by=sort_by,
    )

    if not summaries:
        st.info("No matching patient records found for the current filters.")
        return

    high_count = sum(1 for row in summaries if row["latest_priority"] == "High")
    emergency_count = sum(1 for row in summaries if row["has_emergency_alert"])
    moderate_count = sum(1 for row in summaries if row["latest_priority"] == "Moderate")
    low_count = sum(1 for row in summaries if row["latest_priority"] == "Low")
    unassessed_count = sum(1 for row in summaries if row["latest_priority"] == "Unassessed")

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        render_kpi("High Priority", high_count, f"Emergency alerts: {emergency_count}", tone="high")
    with kpi2:
        render_kpi("Moderate Priority", moderate_count, "Latest demo tier", tone="moderate")
    with kpi3:
        render_kpi("Low Priority", low_count, "Latest demo tier", tone="low")
    with kpi4:
        render_kpi("Unassessed", unassessed_count, "No saved assessments")

    st.markdown(f"#### Matching Patients ({len(summaries)})")
    patients_df = pd.DataFrame(
        [
            {
                "Patient ID": row["patient_id"],
                "Name": row["name"],
                "Age": row["age"],
                "Gender": row["gender"],
                "Latest Priority": row["latest_priority"],
                "Latest Score": row["latest_score"],
                "Emergency Alert": row["emergency_alert"],
                "Assessments": row["assessment_count"],
                "Latest Assessment": row["latest_date"] or "None",
                "Registered At": row["created_at"],
            }
            for row in summaries
        ]
    )
    patients_df["Latest Score"] = pd.array(
        [row["latest_score"] for row in summaries],
        dtype="Int64",
    )
    st.dataframe(patients_df, hide_index=True)

    st.download_button(
        label="Download Filtered Patients CSV",
        data=patients_df.to_csv(index=False).encode("utf-8"),
        file_name="filtered_patient_records.csv",
        mime="text/csv",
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

    pill_class = selected_summary["latest_priority"].lower()
    safe_name = html.escape(selected_patient.name)
    safe_id = html.escape(selected_patient.patient_id)
    safe_priority = html.escape(selected_summary["latest_priority"])
    alert_pill = (
        ' &nbsp; <span class="priority-pill pill-high">Emergency Alert</span>'
        if selected_summary["has_emergency_alert"]
        else ""
    )
    score_text = (
        str(selected_summary["latest_score"])
        if selected_summary["latest_score"] is not None
        else "N/A"
    )
    st.markdown(
        f"""
        <div class="result-card" style="padding:0.85rem 1.1rem;">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <strong>{safe_id} | {safe_name}</strong>
                    <span style="color:#526277; font-size:0.88rem;">
                        &nbsp; Latest score: <span class="mono-value">{score_text}</span>
                        &nbsp; Total assessments: <span class="mono-value">{selected_summary['assessment_count']}</span>
                    </span>
                </div>
                <div><span class="priority-pill pill-{pill_class}">{safe_priority}</span>{alert_pill}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_history, col_update = st.columns([3, 2])

    with col_history:
        st.markdown(f"#### Assessment History: {selected_patient.patient_id}")
        history = manager.get_patient_history(selected_patient.patient_id)
        if not history:
            st.info("No assessments recorded for this patient yet.")
        else:
            history_priority_filter = st.selectbox(
                "Filter History by Priority",
                options=["All", "High", "Moderate", "Low"],
                key=f"history_priority_{selected_patient.patient_id}",
            )
            filtered_history = (
                history
                if history_priority_filter == "All"
                else [item for item in history if item.priority == history_priority_filter]
            )
            if not filtered_history:
                st.info(f"No {history_priority_filter} priority assessments for this patient.")
            else:
                history_df = pd.DataFrame(
                    [
                        {
                            "Assessment ID": item.assessment_id,
                            "Date": item.assessment_date,
                            "Temp (C)": item.temperature_c,
                            "BP (mmHg)": f"{item.systolic_bp}/{item.diastolic_bp}",
                            "Heart Rate": item.heart_rate,
                            "Score": item.risk_score,
                            "Priority": item.priority,
                            "Emergency Alert": "Yes" if item.has_emergency_alert() else "No",
                            "Symptoms": ", ".join(item.symptoms),
                            "Reasons": " | ".join(item.reasons),
                        }
                        for item in filtered_history
                    ]
                )
                st.dataframe(history_df, hide_index=True)

                st.download_button(
                    label="Download Patient History CSV",
                    data=history_df.to_csv(index=False).encode("utf-8"),
                    file_name=f"{selected_patient.patient_id}_history.csv",
                    mime="text/csv",
                )

    with col_update:
        st.markdown("#### Update Patient Details")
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
