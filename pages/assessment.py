import html

import streamlit as st

from modules.patient_manager import PatientManager
from modules.risk_analyzer import RiskAnalyzer
from ui_helpers import priority_pill_html, render_header, render_notice


def render_result(patient, result, guidance):
    safe_name = html.escape(patient.name)
    safe_id = html.escape(patient.patient_id)
    safe_assessment_id = html.escape(result.assessment_id)
    pill_html = priority_pill_html(f"{result.priority} priority", tone=result.priority)

    if result.has_emergency_alert():
        alert_items = "".join(
            f"<li>{html.escape(alert)}</li>" for alert in result.emergency_alerts
        )
        st.markdown(
            f"""
            <div class="alert-banner" role="alert">
                <h4>Emergency warning detected</h4>
                <p>Seek immediate professional emergency care. Do not rely on this
                prototype to delay urgent evaluation.</p>
                <ul>{alert_items}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f"""
        <div class="result-sheet">
            <div class="result-top">
                <div>
                    <div style="font-size:0.8rem; color:#556070;">Assessment <span class="mono-num">{safe_assessment_id}</span></div>
                    <div style="font-size:1.18rem; font-weight:600; color:#111827; margin-block-start:0.1rem;">
                        {safe_name} <span class="mono-num" style="color:#556070; font-weight:500;">({safe_id})</span>
                    </div>
                </div>
                {pill_html}
            </div>
            <div class="result-meta">
                <div>
                    <div class="result-meta-label">Risk points</div>
                    <div class="result-meta-value">{result.risk_score} pts</div>
                </div>
                <div>
                    <div class="result-meta-label">Temperature</div>
                    <div class="result-meta-value">{result.temperature_c:.1f} C</div>
                </div>
                <div>
                    <div class="result-meta-label">Blood pressure</div>
                    <div class="result-meta-value">{result.systolic_bp}/{result.diastolic_bp}</div>
                </div>
                <div>
                    <div class="result-meta-label">Heart rate</div>
                    <div class="result-meta-value">{result.heart_rate} bpm</div>
                </div>
            </div>
            <p class="result-note"><strong>Guidance:</strong> {html.escape(guidance)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.subheader("Rule breakdown")
    for reason in result.reasons:
        st.write(f"- {reason}")

    if result.symptoms:
        st.write(f"**Recorded symptoms:** {', '.join(result.symptoms)}")


def render():
    render_header(
        title="New Assessment",
        subtitle="Enter vital signs and symptoms to calculate a demonstration score.",
    )
    render_notice(
        "Safety",
        "Educational rules only. Does not diagnose conditions or suggest medications. "
        "Call emergency services immediately for serious symptoms.",
    )

    manager = PatientManager()
    analyzer = RiskAnalyzer()
    patients = manager.load_patients()

    if not patients:
        st.info("No patients registered yet. Add a patient in Patient Registration first.")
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
            "Patient",
            options=list(patient_options.keys()),
        )

        st.markdown("**Vital signs**")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            temperature_c = st.number_input(
                "Body temp (C)",
                min_value=30.0,
                max_value=45.0,
                value=36.8,
                step=0.1,
                format="%.1f",
            )
            st.markdown(
                f'<div class="field-hint">Normal demo: {temp_rules["mild_low_max"]:.1f} to {temp_rules["normal_max"]:.1f} C</div>',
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
                f'<div class="field-hint">Normal demo: {bp_rules["low_systolic"]} to {bp_rules["borderline_systolic"] - 1}</div>',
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
                f'<div class="field-hint">Normal demo: {bp_rules["low_diastolic"]} to {bp_rules["borderline_diastolic"] - 1}</div>',
                unsafe_allow_html=True,
            )
        with col4:
            heart_rate = st.number_input(
                "Heart rate (bpm)",
                min_value=20,
                max_value=250,
                value=75,
                step=1,
            )
            st.markdown(
                f'<div class="field-hint">Normal demo: {hr_rules["mild_low"]} to {hr_rules["normal_max"]} bpm</div>',
                unsafe_allow_html=True,
            )

        st.markdown("**Symptoms**")
        sym_col1, sym_col2 = st.columns(2)
        with sym_col1:
            emergency_selected = st.multiselect(
                "Warning symptoms (+5 pts, triggers alert)",
                options=symptom_groups["emergency"],
            )
        with sym_col2:
            standard_selected = st.multiselect(
                "Other symptoms (+1 to +2 pts)",
                options=symptom_groups["standard"],
            )
        custom_symptom_text = st.text_input(
            "Additional symptoms (comma separated, not scored)",
            placeholder="ear discomfort, mild rash",
        )

        submitted = st.form_submit_button("Run assessment and save", type="primary")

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
        st.success(f"Saved assessment {result.assessment_id}.")
        render_result(patient, result, guidance)
    except (ValueError, TypeError) as err:
        st.error(str(err))


render()
