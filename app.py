import streamlit as st


CUSTOM_CSS = """
<style>
.main .block-container {
    max-width: 1180px;
    padding-top: 1.75rem;
    padding-bottom: 2.5rem;
}

.triage-header {
    padding: 0 0 0.75rem 0;
    margin-bottom: 1.25rem;
    border-bottom: 1px solid #CBD5E1;
}

.triage-header h1 {
    font-size: 1.85rem;
    font-weight: 700;
    color: #0F172A;
    margin: 0 0 0.25rem 0;
}

.triage-header p {
    font-size: 0.96rem;
    color: #475569;
    margin: 0;
}

.disclaimer-banner {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-left: 4px solid #1B4D63;
    border-radius: 6px;
    padding: 0.85rem 1rem;
    margin-bottom: 1.25rem;
    color: #334155;
    font-size: 0.9rem;
    line-height: 1.45;
}

.kpi-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.75rem;
}

.kpi-label {
    font-size: 0.82rem;
    font-weight: 600;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.35rem;
}

.kpi-value {
    font-size: 1.9rem;
    font-weight: 700;
    color: #0F172A;
    line-height: 1.15;
}

.kpi-value-low {
    color: #2E7D6B;
}

.kpi-value-moderate {
    color: #B57A1A;
}

.kpi-value-high {
    color: #B43E3A;
}

.kpi-sub {
    font-size: 0.8rem;
    color: #64748B;
    margin-top: 0.25rem;
}

.priority-pill {
    display: inline-block;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}

.pill-low {
    background-color: #E6F4F0;
    color: #1F5F50;
    border: 1px solid #B7E0D5;
}

.pill-moderate {
    background-color: #FDF3E1;
    color: #8A5A0E;
    border: 1px solid #EED096;
}

.pill-high {
    background-color: #FBEAEA;
    color: #8F2C29;
    border: 1px solid #E8B4B2;
}

.result-card {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 1.25rem 1.4rem;
    margin: 1rem 0;
}

.emergency-box {
    background-color: #FBEAEA;
    border: 1px solid #DC9A97;
    border-left: 5px solid #B43E3A;
    border-radius: 6px;
    padding: 1rem 1.15rem;
    margin: 1rem 0;
    color: #5C1B19;
}

.emergency-box h4 {
    margin: 0 0 0.4rem 0;
    font-size: 1.02rem;
    color: #8F2C29;
}

.sidebar-note {
    background-color: #F4F7F9;
    border: 1px solid #CBD5E1;
    border-left: 3px solid #1B4D63;
    border-radius: 4px;
    padding: 0.7rem 0.85rem;
    font-size: 0.82rem;
    color: #334155;
    line-height: 1.4;
    margin-top: 1rem;
}

.mono-value {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
}
</style>
"""


def main():
    st.set_page_config(
        page_title="Smart Patient Triage",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    pages = [
        st.Page("pages/dashboard.py", title="Dashboard", default=True),
        st.Page("pages/registration.py", title="Patient Registration"),
        st.Page("pages/assessment.py", title="New Assessment"),
        st.Page("pages/records.py", title="Patient Records"),
        st.Page("pages/analytics.py", title="Analytics"),
        st.Page("pages/about.py", title="About the Project"),
    ]

    navigation = st.navigation(pages)

    with st.sidebar:
        st.markdown("### Smart Patient Triage")
        st.caption("Educational Prototype Dashboard")
        st.markdown(
            """
            <div class="sidebar-note">
                <strong>Educational Notice:</strong> This application applies
                configurable demonstration rules only. It does not provide
                medical diagnoses, medications, or treatment advice. For any
                urgent symptoms, contact local emergency services immediately.
            </div>
            """,
            unsafe_allow_html=True,
        )

    navigation.run()


main()
