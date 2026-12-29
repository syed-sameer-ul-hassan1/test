import html

import streamlit as st

from modules.patient_manager import PatientManager
from modules.risk_analyzer import RiskAnalyzer


def render_result(patient, result, guidance):
    safe_name = html.escape(patient.name)
    safe_id = html.escape(patient.patient_id)
    safe_assessment_id = html.escape(result.assessment_id)
    priority_class = result.priority.lower()

    if result.has_emergency_alert():
        alert_items = "".join(
            f"<li>{html.escape(alert)}</li>" for alert in result.emergency_alerts
        )
        st.markdown(
            f"""
            <div class="emergency-box">
                <h4>Emergency Warning Indicator Detected</h4>
                <p>Immediate professional emergency assistance is advised. Do not wait or
                rely on this educational prototype to delay urgent care.</p>
                <ul>{alert_items}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f"""
        <div class="result-card">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.5rem;">
                <div>
                    <div style="font-size:0.82rem; color:#526277;">Assessment <span class="mono-value">{safe_assessment_id}</span></div>
                    <div style="font-size:1.2rem; font-weight:700; color:#0F172A;">{safe_name} ({safe_id})</div>
                </div>
                <span class="priority-pill pill-{priority_class}">{result.priority} Priority</span>
            </div>
            <hr style="border:none; border-top:1px solid #E2E8F0; margin:0.85rem 0;">
            <div style="color:#334155; font-size:0.93rem; line-height:1.5;">
                <strong>Demonstration Risk Score:</strong> <span class="mono-value">{result.risk_score}</span><br>
                <strong>Vitals Entered:</strong> Temp <span class="mono-value">{result.temperature_c:.1f} C</span>,
                BP <span class="mono-value">{result.systolic_bp}/{result.diastolic_bp} mmHg</span>,
                Heart Rate <span class="mono-value">{result.heart_rate} bpm</span><br>
                <strong>Guidance:</strong> {html.escape(guidance)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Rule Evaluation Details")
    for reason in result.reasons:
        st.write(f"- {reason}")

    if result.symptoms:
        st.write(f"**Recorded Symptoms:** {', '.join(result.symptoms)}")


def render():
    st.markdown(
        """
        <div class="triage-header">
            <h1>New Assessment</h1>
            <p>Enter vital signs and symptoms to run the rule based demonstration assessment.</p>
        </div>
        <div class="disclaimer-banner">
            <strong>Medical Safety Notice:</strong> This tool uses educational demonstration rules,
            not validated clinical criteria. It does not diagnose conditions or suggest medications.
            If someone has serious symptoms, call emergency services immediately.
        </div>
        """,
        unsafe_allow_html=True,
    )

    manager = PatientManager()
    analyzer = RiskAnalyzer()
    patients = manager.load_patients()

    if not patients:
        st.info(
            "No patients are registered yet. Open Patient Registration first to "
            "create a fictional patient record."
        )
        return

    patient_options = {
        f"{p.patient_id} | {p.name} (Age {p.age}, {p.gender})": p for p in patients
    }
    symptom_groups = analyzer.get_all_symptoms()

    with st.form("new_assessment_form"):
        selected_label = st.selectbox(
            "Select Registered Patient",
            options=list(patient_options.keys()),
        )

        st.markdown("##### Vital Signs")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            temperature_c = st.number_input(
                "Body Temp (C)",
                min_value=30.0,
                max_value=45.0,
                value=36.8,
                step=0.1,
                format="%.1f",
            )
        with col2:
            systolic_bp = st.number_input(
                "Systolic BP (mmHg)",
                min_value=50,
                max_value=300,
                value=120,
                step=1,
            )
        with col3:
            diastolic_bp = st.number_input(
                "Diastolic BP (mmHg)",
                min_value=30,
                max_value=200,
                value=80,
                step=1,
            )
        with col4:
            heart_rate = st.number_input(
                "Heart Rate (bpm)",
                min_value=20,
                max_value=250,
                value=75,
                step=1,
            )

        st.markdown("##### Reported Symptoms")
        sym_col1, sym_col2 = st.columns(2)
        with sym_col1:
            emergency_selected = st.multiselect(
                "Warning Symptoms (trigger emergency banner)",
                options=symptom_groups["emergency"],
            )
        with sym_col2:
            standard_selected = st.multiselect(
                "Other Configured Symptoms",
                options=symptom_groups["standard"],
            )
        custom_symptom_text = st.text_input(
            "Additional Symptoms (optional, comma separated)",
            placeholder="Example: ear discomfort, mild rash",
        )

        submitted = st.form_submit_button("Run Assessment and Save", type="primary")

    if not submitted:
        return

    patient = patient_options[selected_label]
    combined_symptoms = list(emergency_selected) + list(standard_selected)
    if custom_symptom_text.strip():
        combined_symptoms.extend(
            item.strip() for item in custom_symptom_text.split(",") if item.strip()
        )

    try:
        assessment_id = manager.generate_assessment_id()
        result = analyzer.assess(
            assessment_id=assessment_id,
            patient_id=patient.patient_id,
            temperature_c=float(temperature_c),
            systolic_bp=int(systolic_bp),
            diastolic_bp=int(diastolic_bp),
            heart_rate=int(heart_rate),
            symptoms=combined_symptoms,
            patient_age=patient.age,
        )
        manager.save_assessment(result)
        guidance = analyzer.get_priority_guidance(
            result.priority, result.has_emergency_alert()
        )
        st.success(f"Assessment {result.assessment_id} saved to assessments.csv.")
        render_result(patient, result, guidance)
    except (ValueError, TypeError) as err:
        st.error(str(err))


render()
