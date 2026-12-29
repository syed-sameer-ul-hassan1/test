import streamlit as st


CUSTOM_CSS = """
<style>
.main .block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 2.5rem;
}

.triage-header {
    background-color: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-left: 4px solid #154C61;
    border-radius: 10px;
    padding: 1rem 1.25rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}

.triage-header h1 {
    font-size: 1.75rem;
    font-weight: 700;
    color: #0F172A;
    margin: 0 0 0.2rem 0;
    line-height: 1.2;
}

.triage-header p {
    font-size: 0.94rem;
    color: #475569;
    margin: 0;
    line-height: 1.45;
}

.disclaimer-banner {
    background-color: #EBF3F6;
    border: 1px solid #C5DCE4;
    border-left: 4px solid #154C61;
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin-bottom: 1.15rem;
    color: #0F172A;
    font-size: 0.88rem;
    line-height: 1.45;
}

.kpi-card {
    background-color: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-top: 3px solid #CBD5E1;
    border-radius: 10px;
    padding: 0.9rem 1.1rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}

.kpi-card-accent {
    border-top-color: #154C61;
}

.kpi-card-low {
    border-top-color: #2E7D6B;
}

.kpi-card-moderate {
    border-top-color: #C2821B;
}

.kpi-card-high {
    border-top-color: #B43E3A;
}

.kpi-label {
    font-size: 0.76rem;
    font-weight: 700;
    color: #526277;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.3rem;
}

.kpi-value {
    font-size: 1.8rem;
    font-weight: 700;
    color: #0F172A;
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}

.kpi-value-low {
    color: #1C5E4F;
}

.kpi-value-moderate {
    color: #925E0B;
}

.kpi-value-high {
    color: #9E322E;
}

.kpi-sub {
    font-size: 0.8rem;
    color: #526277;
    margin-top: 0.25rem;
}

.priority-pill {
    display: inline-block;
    padding: 0.22rem 0.7rem;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 700;
    letter-spacing: 0.02em;
}

.pill-low {
    background-color: #E6F4F0;
    color: #1C5E4F;
    border: 1px solid #A8D5C8;
}

.pill-moderate {
    background-color: #FDF3E1;
    color: #7C4F08;
    border: 1px solid #E8C580;
}

.pill-high {
    background-color: #FBEAEA;
    color: #8C2623;
    border: 1px solid #E4ABA8;
}

.pill-unassessed {
    background-color: #EEF2F6;
    color: #334155;
    border: 1px solid #CBD5E1;
}

.result-card {
    background-color: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-radius: 10px;
    padding: 1.1rem 1.3rem;
    margin: 0.85rem 0;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
}

.emergency-box {
    background-color: #FBEAEA;
    border: 1px solid #DC9A97;
    border-left: 5px solid #B43E3A;
    border-radius: 6px;
    padding: 0.95rem 1.15rem;
    margin: 0.85rem 0;
    color: #5C1B19;
}

.emergency-box h4 {
    margin: 0 0 0.35rem 0;
    font-size: 1rem;
    color: #8C2623;
}

.sidebar-note {
    background-color: #F8FAFC;
    border: 1px solid #DCE3EC;
    border-left: 3px solid #154C61;
    border-radius: 6px;
    padding: 0.7rem 0.85rem;
    font-size: 0.8rem;
    color: #334155;
    line-height: 1.45;
    margin-top: 1rem;
}

.mono-value {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-variant-numeric: tabular-nums;
}

[data-testid="stForm"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE3EC;
    border-radius: 10px;
    padding: 1.1rem 1.2rem 0.85rem 1.2rem;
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
