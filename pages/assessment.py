import html

import streamlit as st

from modules.patient_manager import PatientManager
from modules.risk_analyzer import RiskAnalyzer
from ui_helpers import priority_pill_html, render_header, render_notice


def render_result(patient, result, guidance):
    safe_name = html.escape(patient.name)
    safe_id = html.escape(patient.patient_id)
    safe_assessment_id = html.escape(result.assessment_id)
    pill_html = priority_pill_html(f"{result.priority} Priority", tone=result.priority)

    if result.has_emergency_alert():
        alert_items = "".join(
            f"<li>{html.escape(alert)}</li>" for alert in result.emergency_alerts
        )
        st.markdown(
            f"""
            <div class="m3-emergency" role="alert">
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
        <div class="m3-result-card">
            <div class="m3-result-head">
                <div>
                    <div style="font-size:0.74rem; color:#526277; text-transform:uppercase; letter-spacing:0.06em; font-weight:700;">
                        Assessment <span class="mono-num">{safe_assessment_id}</span>
                    </div>
                    <div style="font-size:1.25rem; font-weight:700; color:#0F172A; margin-block-start:0.15rem;">
                        {safe_name} <span class="m3-id-pill" style="margin-inline-start:0.35rem;">{safe_id}</span>
                    </div>
                </div>
                {pill_html}
            </div>
            <div class="m3-vitals-grid">
                <div class="m3-vital-tile">
                    <div class="m3-vital-label">Risk Points</div>
                    <div class="m3-vital-value">{result.risk_score} pts</div>
                </div>
                <div class="m3-vital-tile">
                    <div class="m3-vital-label">Body Temp</div>
                    <div class="m3-vital-value">{result.temperature_c:.1f} C</div>
                </div>
                <div class="m3-vital-tile">
                    <div class="m3-vital-label">Blood Pressure</div>
                    <div class="m3-vital-value">{result.systolic_bp}/{result.diastolic_bp}</div>
                </div>
                <div class="m3-vital-tile">
                    <div class="m3-vital-label">Heart Rate</div>
                    <div class="m3-vital-value">{result.heart_rate} bpm</div>
                </div>
            </div>
            <p class="m3-guidance"><strong>Guidance:</strong> {html.escape(guidance)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    detail_left, detail_right = st.columns([1.4, 1.0])
    with detail_left:
        with st.container(border=True):
            st.markdown("**Rule Evaluation Details**")
            reason_items = "".join(
                f"<li>{html.escape(reason)}</li>" for reason in result.reasons
            )
            st.markdown(
                f'<ul class="m3-reason-list">{reason_items}</ul>',
                unsafe_allow_html=True,
            )
    with detail_right:
        with st.container(border=True):
            st.markdown("**Recorded Symptoms**")
            if result.symptoms:
                chips = "".join(
                    f'<span class="m3-chip">{html.escape(symptom)}</span>'
                    for symptom in result.symptoms
                )
                st.markdown(
                    f'<div class="m3-chip-group">{chips}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.caption("No symptoms selected for this assessment.")


def render():
    render_header(
        title="New Assessment",
        subtitle="Record vital signs and symptoms to compute demonstration risk points and triage tier.",
        eyebrow="Triage Evaluation",
    )
    render_notice(
        "Medical Safety Notice",
        "This tool uses educational demonstration rules, not validated clinical criteria. "
        "It does not diagnose conditions or suggest medications. If someone has serious "
        "symptoms, call emergency services immediately.",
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
    rules = analyzer.get_configured_rules()
    temp_rules = rules["temperature_c"]
    bp_rules = rules["blood_pressure"]
    hr_rules = rules["heart_rate"]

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
            st.markdown(
                f'<div class="m3-vital-hint">Baseline: {temp_rules["mild_low_max"]:.1f} to {temp_rules["normal_max"]:.1f} C</div>',
                unsafe_allow_html=True,
            )
        with col2:
            systolic_bp = st.number_input(
                "Systolic BP (mmHg)",
                min_value=50,
                max_value=300,
                value=120,
                step=1,
            )
            st.markdown(
                f'<div class="m3-vital-hint">Baseline: {bp_rules["low_systolic"]} to {bp_rules["borderline_systolic"] - 1} mmHg</div>',
                unsafe_allow_html=True,
            )
        with col3:
            diastolic_bp = st.number_input(
                "Diastolic BP (mmHg)",
                min_value=30,
                max_value=200,
                value=80,
                step=1,
            )
            st.markdown(
                f'<div class="m3-vital-hint">Baseline: {bp_rules["low_diastolic"]} to {bp_rules["borderline_diastolic"] - 1} mmHg</div>',
                unsafe_allow_html=True,
            )
        with col4:
            heart_rate = st.number_input(
                "Heart Rate (bpm)",
                min_value=20,
                max_value=250,
                value=75,
                step=1,
            )
            st.markdown(
                f'<div class="m3-vital-hint">Baseline: {hr_rules["mild_low"]} to {hr_rules["normal_max"]} bpm</div>',
                unsafe_allow_html=True,
            )

        st.markdown("##### Reported Symptoms")
        sym_col1, sym_col2 = st.columns(2)
        with sym_col1:
            emergency_selected = st.multiselect(
                "Warning Symptoms (+5 pts, triggers alert)",
                options=symptom_groups["emergency"],
            )
        with sym_col2:
            standard_selected = st.multiselect(
                "Standard Configured Symptoms (+1 to +2 pts)",
                options=symptom_groups["standard"],
            )
        custom_symptom_text = st.text_input(
            "Additional Symptoms (optional, comma separated, 0 pts)",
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
