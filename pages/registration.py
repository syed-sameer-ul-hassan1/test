import pandas as pd
import streamlit as st

from modules.patient import Patient
from modules.patient_manager import PatientManager


def render():
    st.markdown(
        """
        <div class="triage-header">
            <h1>Patient Registration</h1>
            <p>Register basic fictional patient information for educational demonstration.</p>
        </div>
        <div class="disclaimer-banner">
            <strong>Data Privacy:</strong> Enter fictional demonstration details only.
            This prototype stores only patient ID, name, age, gender, and registration timestamp.
        </div>
        """,
        unsafe_allow_html=True,
    )

    manager = PatientManager()
    next_id = manager.generate_patient_id()

    col_form, col_recent = st.columns([1.1, 1.0])

    with col_form:
        st.markdown(f"**Next Assigned Patient ID:** `{next_id}`")

        with st.form("patient_registration_form", clear_on_submit=True):
            name = st.text_input("Patient Name", placeholder="Example: Sara Ahmed")
            col_age, col_gender = st.columns(2)
            with col_age:
                age = st.number_input(
                    "Age (years)",
                    min_value=0,
                    max_value=120,
                    value=30,
                    step=1,
                )
            with col_gender:
                gender = st.selectbox("Gender", options=list(Patient.VALID_GENDERS))

            submitted = st.form_submit_button("Register Patient", type="primary")

        if submitted:
            try:
                patient = manager.register_patient(
                    name=name,
                    age=int(age),
                    gender=gender,
                )
                st.success(
                    f"Registered patient {patient.name} with ID {patient.patient_id}."
                )
            except ValueError as err:
                st.error(str(err))

    with col_recent:
        st.markdown("#### Recently Registered Patients")
        patients = manager.load_patients()
        if not patients:
            st.info("No patients are currently registered.")
            return

        rows = [patient.get_details() for patient in reversed(patients[-8:])]
        display_df = pd.DataFrame(rows).rename(
            columns={
                "patient_id": "Patient ID",
                "name": "Name",
                "age": "Age",
                "gender": "Gender",
                "created_at": "Registered At",
            }
        )
        st.dataframe(display_df, hide_index=True)


render()
