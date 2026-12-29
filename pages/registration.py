import html

import pandas as pd
import streamlit as st

from modules.patient import Patient
from modules.patient_manager import PatientManager
from ui_helpers import render_header, render_notice, render_section_title


def render():
    render_header(
        title="Patient Registration",
        subtitle="Create fictional patient profiles with automatic sequential identifiers.",
        eyebrow="Patient Intake",
    )
    render_notice(
        "Data Privacy",
        "Enter fictional demonstration details only. This prototype stores only patient ID, "
        "name, age, gender, and registration timestamp.",
    )

    manager = PatientManager()
    next_id = html.escape(manager.generate_patient_id())

    col_form, col_recent = st.columns([1.08, 1.0])

    with col_form:
        render_section_title(
            "New Patient Profile",
            "IDs increment automatically after each saved record.",
        )
        st.markdown(
            f'<div style="margin-block-end:0.65rem; font-size:0.88rem; color:#475569;">'
            f'Next assigned ID: <span class="m3-id-pill">{next_id}</span></div>',
            unsafe_allow_html=True,
        )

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
        patients = manager.load_patients()
        shown_count = min(len(patients), 8)
        caption = (
            f"Showing latest {shown_count} of {len(patients)} registered patients."
            if patients
            else "Registered records appear here once added."
        )
        render_section_title("Recently Registered", caption)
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
        with st.container(border=True):
            st.dataframe(
                display_df,
                hide_index=True,
                column_config={
                    "Age": st.column_config.NumberColumn(format="%d"),
                },
            )


render()
