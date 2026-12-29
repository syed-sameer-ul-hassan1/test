import streamlit as st


CUSTOM_CSS = """
<style>
:root {
    --md-surface: #F0F4F9;
    --md-surface-lowest: #FFFFFF;
    --md-surface-container-low: #F8FAFD;
    --md-surface-container: #E9EEF6;
    --md-surface-container-high: #DDE3EA;
    --md-outline-variant: #E0E3E7;
    --md-outline: #747775;

    --md-on-surface: #1F1F1F;
    --md-on-surface-secondary: #444746;
    --md-on-surface-muted: #5F6368;

    --md-primary: #0B57D0;
    --md-primary-hover: #0842A0;
    --md-secondary-container: #C2E7FF;
    --md-on-secondary-container: #001D35;

    --md-low-bg: #E6F4EA;
    --md-low-ink: #0D652D;
    --md-low-accent: #137333;
    --md-mod-bg: #FEF7E0;
    --md-mod-ink: #8D4B00;
    --md-mod-accent: #B06000;
    --md-high-bg: #FCE8E6;
    --md-high-ink: #A50E0E;
    --md-high-accent: #C5221F;
    --md-neutral-bg: #F1F3F4;
    --md-neutral-ink: #3C4043;
    --md-neutral-accent: #5F6368;

    --md-shape-sm: 8px;
    --md-shape-md: 12px;
    --md-shape-lg: 20px;
    --md-shape-xl: 24px;
    --md-shape-full: 9999px;

    --md-elev-float: 0 1px 3px rgba(60, 64, 67, 0.12), 0 6px 16px rgba(60, 64, 67, 0.08);
    --md-elev-btn: 0 1px 2px rgba(60, 64, 67, 0.2), 0 1px 3px 1px rgba(60, 64, 67, 0.12);
}

.stApp {
    background-color: var(--md-surface);
}

html,
body,
.stApp,
main,
.main,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
section,
div,
textarea,
[data-testid="stSidebar"] > div:first-child,
[data-testid="stDataFrame"] * {
    scrollbar-width: none !important;
    scrollbar-color: transparent transparent !important;
    -ms-overflow-style: none !important;
}

html::-webkit-scrollbar,
body::-webkit-scrollbar,
main::-webkit-scrollbar,
.main::-webkit-scrollbar,
.stApp::-webkit-scrollbar,
[data-testid="stAppViewContainer"]::-webkit-scrollbar,
[data-testid="stMain"]::-webkit-scrollbar,
::-webkit-scrollbar {
    width: 0 !important;
    height: 0 !important;
    background: transparent !important;
    display: none !important;
}

::-webkit-scrollbar-track,
::-webkit-scrollbar-track-piece,
::-webkit-scrollbar-thumb,
::-webkit-scrollbar-button,
::-webkit-scrollbar-corner {
    background: transparent !important;
    border: none !important;
}

html,
body,
.stApp,
.stApp *:not(input):not(textarea):not([contenteditable="true"]) {
    -webkit-user-select: none !important;
    -moz-user-select: none !important;
    -ms-user-select: none !important;
    user-select: none !important;
}

input,
textarea,
[contenteditable="true"] {
    -webkit-user-select: text !important;
    -moz-user-select: text !important;
    -ms-user-select: text !important;
    user-select: text !important;
}

.stApp *:not(input):not(textarea):not([contenteditable="true"])::selection {
    background: transparent !important;
}

.stAppDeployButton,
[data-testid="stAppDeployButton"],
[data-testid="stDeployButton"],
#MainMenu,
[data-testid="stMainMenu"],
footer {
    display: none !important;
}

.main .block-container {
    max-width: 1220px;
    padding-block: 0.75rem 3rem;
    padding-inline: 1.5rem;
}

.mono-num {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-variant-numeric: tabular-nums;
}

.page-head {
    background-color: var(--md-surface-lowest);
    border: none;
    border-radius: var(--md-shape-lg);
    padding: 1.25rem 1.5rem;
    margin-block-end: 1.15rem;
}

.page-head h1 {
    font-size: clamp(1.45rem, 1.25rem + 0.5vw, 1.8rem);
    font-weight: 500;
    letter-spacing: -0.02em;
    color: var(--md-on-surface);
    margin: 0 0 0.2rem 0;
    line-height: 1.22;
}

.page-head p {
    font-size: 0.93rem;
    color: var(--md-on-surface-secondary);
    margin: 0;
    line-height: 1.45;
    max-width: 72ch;
}

.stat-card {
    background-color: var(--md-surface-lowest);
    border: none;
    border-radius: var(--md-shape-lg);
    padding: 1.05rem 1.2rem;
    margin-block-end: 0.85rem;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 100%;
}

.stat-label {
    font-size: 0.82rem;
    font-weight: 500;
    color: var(--md-on-surface-muted);
    margin-block-end: 0.35rem;
}

.stat-value {
    font-size: clamp(1.5rem, 1.32rem + 0.4vw, 1.85rem);
    font-weight: 500;
    letter-spacing: -0.025em;
    color: var(--md-on-surface);
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}

.stat-val-low {
    color: var(--md-low-ink);
}

.stat-val-moderate {
    color: var(--md-mod-ink);
}

.stat-val-high {
    color: var(--md-high-ink);
}

.stat-sub {
    font-size: 0.79rem;
    color: var(--md-on-surface-muted);
    margin-block-start: 0.3rem;
    line-height: 1.35;
}

.status-pill {
    display: inline-block;
    padding: 0.24rem 0.75rem;
    border-radius: var(--md-shape-full);
    font-size: 0.78rem;
    font-weight: 600;
    line-height: 1.3;
    border: none;
}

.status-low {
    background-color: var(--md-low-bg);
    color: var(--md-low-ink);
}

.status-moderate {
    background-color: var(--md-mod-bg);
    color: var(--md-mod-ink);
}

.status-high {
    background-color: var(--md-high-bg);
    color: var(--md-high-ink);
}

.status-unassessed {
    background-color: var(--md-neutral-bg);
    color: var(--md-neutral-ink);
}

.acuity-low {
    border-inline-start: 4px solid var(--md-low-accent);
}

.acuity-moderate {
    border-inline-start: 4px solid var(--md-mod-accent);
}

.acuity-high {
    border-inline-start: 4px solid var(--md-high-accent);
}

.acuity-unassessed {
    border-inline-start: 4px solid var(--md-neutral-accent);
}

.result-sheet {
    background-color: var(--md-surface-lowest);
    border: none;
    border-radius: var(--md-shape-lg);
    padding: 1.25rem 1.4rem;
    margin-block: 0.85rem 1.1rem;
}

.result-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 0.6rem;
    padding-block-end: 0.85rem;
    margin-block-end: 0.9rem;
    border-bottom: 1px solid var(--md-outline-variant);
}

.result-meta {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
    gap: 0.7rem;
    margin-block-end: 0.9rem;
}

.result-meta > div {
    background-color: var(--md-surface-container-low);
    border-radius: var(--md-shape-md);
    padding: 0.65rem 0.85rem;
}

.result-meta-label {
    font-size: 0.76rem;
    color: var(--md-on-surface-muted);
    margin-block-end: 0.12rem;
}

.result-meta-value {
    font-size: 1.02rem;
    font-weight: 600;
    color: var(--md-on-surface);
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-variant-numeric: tabular-nums;
}

.result-note {
    font-size: 0.9rem;
    color: var(--md-on-surface-secondary);
    line-height: 1.5;
    margin: 0;
}

.alert-banner {
    background-color: var(--md-high-bg);
    border: none;
    border-inline-start: 4px solid var(--md-high-accent);
    border-radius: var(--md-shape-lg);
    padding: 1rem 1.2rem;
    margin-block: 0.85rem 1rem;
    color: #5C1010;
}

.alert-banner h4 {
    margin: 0 0 0.3rem 0;
    font-size: 0.97rem;
    font-weight: 600;
    color: var(--md-high-ink);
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
    color: var(--md-on-surface-muted);
    margin: -0.35rem 0 0.35rem 0;
}

[data-testid="stSidebar"],
[data-testid="stSidebar"]::before,
[data-testid="stSidebar"]::after,
[data-testid="stSidebar"] > div:not(:first-child),
[data-testid="stSidebar"] div[style*="col-resize"],
[data-testid="stSidebarNavSeparator"],
[data-testid="stMain"],
[data-testid="stAppViewContainer"] {
    border: none !important;
    border-right: none !important;
    border-left: none !important;
    border-inline-start: none !important;
    border-inline-end: none !important;
}

[data-testid="stSidebar"] > div:not(:first-child),
[data-testid="stSidebar"] div[style*="col-resize"],
[data-testid="stSidebarNavSeparator"] {
    background: transparent !important;
    box-shadow: none !important;
}

[data-testid="stSidebar"] {
    background-color: var(--md-surface-lowest);
}

@media (min-width: 769px) {
    [data-testid="stHeader"] {
        background-color: transparent !important;
    }

    section[data-testid="stSidebar"] {
        background-color: transparent !important;
        border: none !important;
        box-shadow: none !important;
        top: 0 !important;
        height: 100vh !important;
        height: 100dvh !important;
        padding: 0.9rem 0.35rem 0.9rem 0.9rem !important;
        box-sizing: border-box !important;
    }

    section[data-testid="stSidebar"] > div:first-child {
        box-sizing: border-box !important;
        width: 100% !important;
        height: calc(100vh - 1.8rem) !important;
        height: calc(100dvh - 1.8rem) !important;
        max-height: calc(100dvh - 1.8rem) !important;
        background-color: var(--md-surface-lowest) !important;
        border: none !important;
        border-radius: var(--md-shape-xl) !important;
        box-shadow: var(--md-elev-float) !important;
        overflow-y: auto !important;
        overflow-x: hidden !important;
    }

    section[data-testid="stSidebar"][aria-expanded="false"] {
        padding: 0 !important;
        min-width: 0 !important;
        width: 0 !important;
        overflow: hidden !important;
    }

    section[data-testid="stSidebar"][aria-expanded="false"] > div:first-child {
        box-shadow: none !important;
        border: none !important;
    }
}

[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    padding-block-start: 0.45rem;
    padding-inline: 0.2rem;
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: var(--md-shape-full);
    padding-block: 0.54rem;
    padding-inline: 1rem;
    margin-block: 0.16rem;
    font-weight: 500;
    color: var(--md-on-surface-secondary);
    transition: background-color 140ms ease, color 140ms ease;
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
    background-color: var(--md-surface-container);
    color: var(--md-on-surface);
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background-color: var(--md-secondary-container);
    color: var(--md-on-secondary-container);
    font-weight: 600;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--md-surface-lowest);
    border: none !important;
    border-radius: var(--md-shape-lg);
}

[data-testid="stForm"] {
    background-color: var(--md-surface-lowest);
    border: none;
    border-radius: var(--md-shape-lg);
    padding: 1.35rem 1.45rem 1rem 1.45rem;
}

[data-baseweb="input"],
[data-baseweb="select"] > div,
[data-testid="stNumberInput"] > div,
[data-testid="stMultiSelect"] > div {
    border-radius: var(--md-shape-md);
    border-color: var(--md-outline-variant);
    background-color: var(--md-surface-container-low);
}

[data-testid="stDataFrame"] {
    background-color: var(--md-surface-lowest);
    border: 1px solid var(--md-outline-variant);
    border-radius: var(--md-shape-lg);
    overflow: hidden;
}

[data-testid="stAlert"] {
    border-radius: var(--md-shape-md);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0.35rem;
    border-bottom: 1px solid var(--md-outline-variant);
}

.stTabs [data-baseweb="tab"] {
    border-radius: var(--md-shape-sm) var(--md-shape-sm) 0 0;
    padding-block: 0.55rem;
    padding-inline: 1rem;
    font-weight: 500;
    color: var(--md-on-surface-muted);
}

.stTabs [data-baseweb="tab"]:hover {
    background-color: var(--md-surface-container);
    color: var(--md-on-surface);
}

.stTabs [aria-selected="true"] {
    color: var(--md-primary);
    font-weight: 600;
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: var(--md-primary);
    height: 3px;
    border-radius: 3px 3px 0 0;
}

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    border-radius: var(--md-shape-full);
    padding-inline: 1.25rem;
    font-weight: 500;
    border-color: var(--md-outline-variant);
    transition: background-color 140ms ease, box-shadow 140ms ease;
}

.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background-color: var(--md-primary);
    border-color: var(--md-primary);
    color: #FFFFFF;
}

.stButton > button[kind="primary"]:hover:not(:disabled),
.stFormSubmitButton > button[kind="primary"]:hover:not(:disabled) {
    background-color: var(--md-primary-hover);
    border-color: var(--md-primary-hover);
    box-shadow: var(--md-elev-btn);
}

.stDownloadButton > button:hover:not(:disabled) {
    background-color: var(--md-surface-container);
}

:where(a, button, input, select, textarea, summary, [tabindex]):focus-visible {
    outline: 2px solid var(--md-primary);
    outline-offset: 2px;
}

@media (prefers-reduced-motion: reduce) {
    [data-testid="stSidebar"] [data-testid="stSidebarNavLink"],
    .stButton > button,
    .stFormSubmitButton > button,
    .stDownloadButton > button {
        transition: none;
    }
}

@media (forced-colors: active) {
    .page-head,
    .stat-card,
    .status-pill,
    .result-sheet,
    .alert-banner,
    [data-testid="stDataFrame"],
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stForm"],
    section[data-testid="stSidebar"] > div:first-child {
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
    ]

    navigation = st.navigation(pages)
    navigation.run()


main()
