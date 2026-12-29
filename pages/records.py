import pandas as pd
import streamlit as st

from modules.patient import Patient
from modules.patient_manager import PatientManager


def render():
    st.markdown(
        """
        <div class="triage-header">
            <h1>Patient Records</h1>
            <p>Search registered patients, inspect assessment history, and update patient details.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    update_notice = st.session_state.pop("record_update_message", None)
    if update_notice:
        st.success(update_notice)

    manager = PatientManager()
    search_query = st.text_input(
        "Search by Patient ID or Name",
        placeholder="Example: P001 or Sara",
    )
    matches = manager.search_patients(search_query)

    if not matches:
        st.info("No matching patient records found.")
        return

    st.markdown(f"#### Matching Patients ({len(matches)})")
    patients_df = pd.DataFrame([p.get_details() for p in matches]).rename(
        columns={
            "patient_id": "Patient ID",
            "name": "Name",
            "age": "Age",
            "gender": "Gender",
            "created_at": "Registered At",
        }
    )
    st.dataframe(patients_df, hide_index=True)

    patient_map = {f"{p.patient_id} | {p.name}": p for p in matches}
    selected_key = st.selectbox(
        "Select Patient to View History or Update",
        options=list(patient_map.keys()),
    )
    selected_patient = patient_map[selected_key]

    col_history, col_update = st.columns([3, 2])

    with col_history:
        st.markdown(f"#### Assessment History: {selected_patient.patient_id}")
        history = manager.get_patient_history(selected_patient.patient_id)
        if not history:
            st.info("No assessments recorded for this patient yet.")
        else:
            history_rows = []
            for item in history:
                history_rows.append(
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
                )
            history_df = pd.DataFrame(history_rows)
            st.dataframe(history_df, hide_index=True)

            csv_bytes = history_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Download Patient History CSV",
                data=csv_bytes,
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
