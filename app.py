import streamlit as st


CUSTOM_CSS = """
<style>
:root {
    --bg: #F6F7F9;
    --surface: #FFFFFF;
    --surface-subtle: #F8FAFC;
    --border: #E2E6EC;
    --border-strong: #CBD2DC;
    --ink: #111827;
    --ink-secondary: #374151;
    --ink-muted: #556070;
    --accent: #0F5C73;
    --accent-hover: #0B4658;
    --accent-tint: #EDF4F7;
    --low-ink: #175C4A;
    --low-bg: #EAF5F1;
    --low-border: #C3E0D6;
    --mod-ink: #7A4B04;
    --mod-bg: #FEF5E3;
    --mod-border: #EED5A4;
    --high-ink: #8E231E;
    --high-bg: #FDECEA;
    --high-border: #E9B9B5;
}

.main .block-container {
    max-width: 1200px;
    padding-block: 1.5rem 2.75rem;
    padding-inline: 1.5rem;
}

.mono-num {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-variant-numeric: tabular-nums;
}

.page-head {
    padding-block-end: 0.9rem;
    margin-block-end: 1.15rem;
    border-bottom: 1px solid var(--border);
}

.page-head h1 {
    font-size: clamp(1.4rem, 1.25rem + 0.45vw, 1.7rem);
    font-weight: 600;
    letter-spacing: -0.02em;
    color: var(--ink);
    margin: 0 0 0.2rem 0;
    line-height: 1.25;
}

.page-head p {
    font-size: 0.92rem;
    color: var(--ink-muted);
    margin: 0;
    line-height: 1.45;
    max-width: 72ch;
}

.inline-notice {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 6px;
    padding: 0.72rem 0.95rem;
    margin-block-end: 1.2rem;
    color: var(--ink-secondary);
    font-size: 0.87rem;
    line-height: 1.45;
}

.stat-card {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.9rem 1rem;
    margin-block-end: 0.85rem;
    box-shadow: 0 1px 2px rgba(17, 24, 39, 0.03);
}

.stat-label {
    font-size: 0.8rem;
    font-weight: 500;
    color: var(--ink-muted);
    margin-block-end: 0.3rem;
}

.stat-value {
    font-size: clamp(1.45rem, 1.3rem + 0.35vw, 1.75rem);
    font-weight: 600;
    letter-spacing: -0.02em;
    color: var(--ink);
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}

.stat-val-low {
    color: var(--low-ink);
}

.stat-val-moderate {
    color: var(--mod-ink);
}

.stat-val-high {
    color: var(--high-ink);
}

.stat-sub {
    font-size: 0.78rem;
    color: var(--ink-muted);
    margin-block-start: 0.25rem;
    line-height: 1.35;
}

.status-pill {
    display: inline-block;
    padding: 0.18rem 0.6rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 600;
    line-height: 1.3;
}

.status-low {
    background-color: var(--low-bg);
    color: var(--low-ink);
    border: 1px solid var(--low-border);
}

.status-moderate {
    background-color: var(--mod-bg);
    color: var(--mod-ink);
    border: 1px solid var(--mod-border);
}

.status-high {
    background-color: var(--high-bg);
    color: var(--high-ink);
    border: 1px solid var(--high-border);
}

.status-unassessed {
    background-color: #F1F3F6;
    color: var(--ink-secondary);
    border: 1px solid var(--border-strong);
}

.result-sheet {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1.15rem 1.3rem;
    margin-block: 0.85rem 1.1rem;
    box-shadow: 0 1px 2px rgba(17, 24, 39, 0.03);
}

.result-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 0.6rem;
    padding-block-end: 0.8rem;
    margin-block-end: 0.85rem;
    border-bottom: 1px solid var(--border);
}

.result-meta {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 0.65rem 1rem;
    margin-block-end: 0.85rem;
}

.result-meta-label {
    font-size: 0.76rem;
    color: var(--ink-muted);
    margin-block-end: 0.1rem;
}

.result-meta-value {
    font-size: 1rem;
    font-weight: 600;
    color: var(--ink);
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-variant-numeric: tabular-nums;
}

.result-note {
    font-size: 0.9rem;
    color: var(--ink-secondary);
    line-height: 1.5;
    margin: 0;
}

.alert-banner {
    background-color: var(--high-bg);
    border: 1px solid var(--high-border);
    border-left: 4px solid #B3261E;
    border-radius: 6px;
    padding: 0.9rem 1.05rem;
    margin-block: 0.85rem 1rem;
    color: #5C1814;
}

.alert-banner h4 {
    margin: 0 0 0.3rem 0;
    font-size: 0.96rem;
    font-weight: 600;
    color: var(--high-ink);
}

.alert-banner p {
    margin: 0 0 0.4rem 0;
    font-size: 0.88rem;
    line-height: 1.45;
}

.alert-banner ul {
    margin: 0;
    padding-inline-start: 1.15rem;
    font-size: 0.86rem;
    line-height: 1.45;
}

.field-hint {
    font-size: 0.76rem;
    color: var(--ink-muted);
    margin: -0.35rem 0 0.35rem 0;
}

.sidebar-head {
    padding-block-end: 0.75rem;
    margin-block-end: 0.55rem;
    border-bottom: 1px solid var(--border);
}

.sidebar-title {
    font-size: 1rem;
    font-weight: 600;
    color: var(--ink);
    letter-spacing: -0.01em;
    line-height: 1.25;
}

.sidebar-sub {
    font-size: 0.78rem;
    color: var(--ink-muted);
    margin-block-start: 0.15rem;
}

.sidebar-note {
    background-color: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 0.72rem 0.82rem;
    font-size: 0.79rem;
    color: var(--ink-secondary);
    line-height: 1.45;
    margin-block-start: 1.1rem;
}

[data-testid="stSidebar"] {
    background-color: var(--surface);
    border-inline-end: 1px solid var(--border);
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: 6px;
    padding-block: 0.42rem;
    padding-inline: 0.65rem;
    margin-block: 0.1rem;
    font-weight: 500;
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background-color: var(--accent-tint);
    color: var(--accent);
    font-weight: 600;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--surface);
    border-color: var(--border);
    border-radius: 8px;
}

[data-testid="stForm"] {
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 1.15rem 1.25rem 0.9rem 1.25rem;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0.25rem;
    border-bottom: 1px solid var(--border);
}

.stTabs [data-baseweb="tab"] {
    padding-block: 0.45rem;
    padding-inline: 0.85rem;
    font-weight: 500;
    color: var(--ink-muted);
}

.stTabs [aria-selected="true"] {
    color: var(--accent);
    font-weight: 600;
}

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    border-radius: 6px;
    font-weight: 500;
}

.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background-color: var(--accent);
    border-color: var(--accent);
}

.stButton > button[kind="primary"]:hover:not(:disabled),
.stFormSubmitButton > button[kind="primary"]:hover:not(:disabled) {
    background-color: var(--accent-hover);
}

:where(a, button, input, select, textarea, summary, [tabindex]):focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}

@media (forced-colors: active) {
    .stat-card,
    .status-pill,
    .result-sheet,
    .alert-banner,
    .inline-notice,
    .sidebar-note {
        border: 1px solid CanvasText;
    }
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
        st.markdown(
            """
            <div class="sidebar-head">
                <div class="sidebar-title">Smart Patient Triage</div>
                <div class="sidebar-sub">Demo dashboard (fictional data)</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="sidebar-note">
                <strong>Notice:</strong> Demonstration rules only. Does not diagnose
                conditions or recommend treatments. Contact local emergency services
                for urgent symptoms.
            </div>
            """,
            unsafe_allow_html=True,
        )

    navigation.run()


main()
