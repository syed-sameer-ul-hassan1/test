import pandas as pd
import streamlit as st

from modules.patient import Patient
from modules.patient_manager import PatientManager
from ui_helpers import render_header, render_notice


def render():
    render_header(
        title="Patient Registration",
        subtitle="Add a fictional patient record. IDs are assigned automatically.",
    )
    render_notice(
        "Privacy",
        "Use fictional details only. Stored fields are patient ID, name, age, "
        "gender, and registration timestamp.",
    )

    manager = PatientManager()
    next_id = manager.generate_patient_id()

    col_form, col_recent = st.columns([1.05, 1.0])

    with col_form:
        st.subheader("New patient")
        st.caption(f"Next ID: {next_id}")

        with st.form("patient_registration_form", clear_on_submit=True):
            name = st.text_input("Patient name", placeholder="Sara Ahmed")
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

            submitted = st.form_submit_button("Register patient", type="primary")

        if submitted:
            try:
                patient = manager.register_patient(
                    name=name,
                    age=int(age),
                    gender=gender,
                )
                st.success(f"Saved {patient.name} ({patient.patient_id}).")
            except ValueError as err:
                st.error(str(err))

    with col_recent:
        patients = manager.load_patients()
        st.subheader("Recently registered")
        if not patients:
            st.info("No patients registered yet.")
            return

        shown_count = min(len(patients), 8)
        st.caption(f"Latest {shown_count} of {len(patients)} records.")
        rows = [patient.get_details() for patient in reversed(patients[-8:])]
        display_df = pd.DataFrame(rows).rename(
            columns={
                "patient_id": "Patient ID",
                "name": "Name",
                "age": "Age",
                "gender": "Gender",
                "created_at": "Registered",
            }
        )
        st.dataframe(
            display_df,
            hide_index=True,
            column_config={
                "Age": st.column_config.NumberColumn(format="%d"),
            },
        )


render()
