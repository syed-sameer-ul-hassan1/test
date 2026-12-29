import streamlit as st


CUSTOM_CSS = """
<style>
:root {
    --m3-surface: #F4F6F9;
    --m3-surface-lowest: #FFFFFF;
    --m3-surface-low: #F8FAFC;
    --m3-surface-container: #EEF2F6;
    --m3-surface-high: #E3E9F0;
    --m3-surface-glass: rgba(255, 255, 255, 0.88);
    --m3-outline: #64748B;
    --m3-outline-variant: #DCE3EC;
    --m3-on-surface: #0F172A;
    --m3-on-surface-variant: #475569;
    --m3-on-surface-muted: #526277;

    --m3-primary: #0B5D7A;
    --m3-primary-hover: #084860;
    --m3-primary-container: #D8ECF3;
    --m3-on-primary-container: #063B4F;

    --m3-low-accent: #1E7A63;
    --m3-low-container: #E1F4EE;
    --m3-on-low-container: #115242;

    --m3-mod-accent: #B8730B;
    --m3-mod-container: #FEF1D6;
    --m3-on-mod-container: #754700;

    --m3-high-accent: #B3261E;
    --m3-high-container: #FCE8E6;
    --m3-on-high-container: #8C1D18;

    --m3-unassessed-accent: #64748B;
    --m3-unassessed-container: #EEF2F6;
    --m3-on-unassessed-container: #334155;

    --m3-elev-1: 0 1px 2px rgba(15, 23, 42, 0.04), 0 4px 14px rgba(15, 23, 42, 0.045);
    --m3-elev-2: 0 2px 6px rgba(15, 23, 42, 0.05), 0 10px 26px rgba(15, 23, 42, 0.07);
    --m3-elev-float: 0 4px 12px rgba(15, 23, 42, 0.06), 0 16px 36px rgba(15, 23, 42, 0.08);

    --m3-radius-sm: 0.75rem;
    --m3-radius-md: 1rem;
    --m3-radius-lg: 1.25rem;
    --m3-radius-xl: 1.5rem;
    --m3-radius-pill: 999px;
    --m3-ease: cubic-bezier(0.2, 0, 0, 1);
}

.main .block-container {
    max-width: 1240px;
    padding-block: 1rem 3rem;
    padding-inline: 1.5rem;
    scrollbar-gutter: stable;
}

.mono-num {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-variant-numeric: tabular-nums;
}

.m3-topbar {
    position: sticky;
    top: 0.75rem;
    z-index: 40;
    background-color: var(--m3-surface-lowest);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-xl);
    padding-block: 1.05rem;
    padding-inline: 1.45rem;
    margin-block-end: 1rem;
    box-shadow: var(--m3-elev-float);
}

@supports (backdrop-filter: blur(16px)) {
    .m3-topbar {
        background-color: var(--m3-surface-glass);
        backdrop-filter: blur(18px) saturate(160%);
        -webkit-backdrop-filter: blur(18px) saturate(160%);
    }
}

.m3-eyebrow {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--m3-primary);
    text-transform: uppercase;
    letter-spacing: 0.09em;
    margin-block-end: 0.2rem;
}

.m3-topbar h1 {
    font-size: clamp(1.4rem, 1.15rem + 0.75vw, 1.9rem);
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--m3-on-surface);
    margin: 0 0 0.2rem 0;
    line-height: 1.18;
    text-wrap: balance;
}

.m3-topbar p {
    font-size: 0.92rem;
    color: var(--m3-on-surface-variant);
    margin: 0;
    line-height: 1.45;
    max-width: 72ch;
    text-wrap: pretty;
}

.m3-banner {
    background-color: var(--m3-primary-container);
    border: 1px solid #B7D8E3;
    border-radius: var(--m3-radius-md);
    padding-block: 0.78rem;
    padding-inline: 1.05rem;
    margin-block-end: 1.15rem;
    color: var(--m3-on-primary-container);
    font-size: 0.87rem;
    line-height: 1.5;
}

.m3-section-head {
    margin-block: 1.35rem 0.65rem;
}

.m3-section-title {
    font-size: 1.08rem;
    font-weight: 700;
    letter-spacing: -0.01em;
    color: var(--m3-on-surface);
    margin: 0;
    line-height: 1.25;
    text-wrap: balance;
}

.m3-section-sub {
    font-size: 0.84rem;
    color: var(--m3-on-surface-muted);
    margin: 0.15rem 0 0 0;
    line-height: 1.4;
}

.m3-card {
    background-color: var(--m3-surface-lowest);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-lg);
    padding: 1.15rem 1.3rem;
    box-shadow: var(--m3-elev-1);
}

.m3-kpi {
    background-color: var(--m3-surface-lowest);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-lg);
    padding: 1rem 1.15rem;
    margin-block-end: 0.75rem;
    box-shadow: var(--m3-elev-1);
    transition: box-shadow 180ms var(--m3-ease), translate 180ms var(--m3-ease);
}

.m3-kpi:hover {
    box-shadow: var(--m3-elev-2);
    translate: 0 -2px;
}

.m3-kpi-primary {
    border-top: 3px solid var(--m3-primary);
}

.m3-kpi-low {
    background-color: #F4FBF8;
    border-color: #CBE8DE;
    border-top: 3px solid var(--m3-low-accent);
}

.m3-kpi-moderate {
    background-color: #FFFAF0;
    border-color: #F1DAB0;
    border-top: 3px solid var(--m3-mod-accent);
}

.m3-kpi-high {
    background-color: #FEF6F5;
    border-color: #F0C6C3;
    border-top: 3px solid var(--m3-high-accent);
}

.m3-kpi-neutral {
    background-color: var(--m3-surface-low);
    border-top: 3px solid var(--m3-unassessed-accent);
}

.m3-kpi-label {
    font-size: 0.74rem;
    font-weight: 700;
    color: var(--m3-on-surface-muted);
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-block-end: 0.35rem;
}

.m3-kpi-value {
    font-size: clamp(1.55rem, 1.35rem + 0.55vw, 1.95rem);
    font-weight: 700;
    letter-spacing: -0.025em;
    color: var(--m3-on-surface);
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
}

.m3-kpi-low .m3-kpi-value {
    color: var(--m3-on-low-container);
}

.m3-kpi-moderate .m3-kpi-value {
    color: var(--m3-on-mod-container);
}

.m3-kpi-high .m3-kpi-value {
    color: var(--m3-on-high-container);
}

.m3-kpi-sub {
    font-size: 0.8rem;
    color: var(--m3-on-surface-muted);
    margin-block-start: 0.3rem;
    line-height: 1.35;
}

.m3-bar-card {
    padding: 0.95rem 1.2rem;
    margin-block: 0.2rem 1rem;
}

.m3-bar-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-block-end: 0.6rem;
}

.m3-bar-title {
    font-size: 0.76rem;
    font-weight: 700;
    color: var(--m3-on-surface-variant);
    text-transform: uppercase;
    letter-spacing: 0.06em;
}

.m3-bar-total {
    font-size: 0.82rem;
    color: var(--m3-on-surface-muted);
}

.m3-bar-track {
    display: flex;
    width: 100%;
    height: 0.7rem;
    background-color: var(--m3-surface-high);
    border-radius: var(--m3-radius-pill);
    overflow: hidden;
    gap: 2px;
}

.m3-bar-seg {
    height: 100%;
}

.m3-seg-high {
    background-color: var(--m3-high-accent);
}

.m3-seg-moderate {
    background-color: var(--m3-mod-accent);
}

.m3-seg-low {
    background-color: var(--m3-low-accent);
}

.m3-seg-unassessed {
    background-color: var(--m3-unassessed-accent);
}

.m3-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem 1.25rem;
    margin-block-start: 0.65rem;
    font-size: 0.82rem;
    color: var(--m3-on-surface-variant);
}

.m3-legend-item {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
}

.m3-legend-swatch {
    display: inline-block;
    width: 0.6rem;
    height: 0.6rem;
    border-radius: 3px;
}

.m3-pill {
    display: inline-block;
    padding-block: 0.24rem;
    padding-inline: 0.78rem;
    border-radius: var(--m3-radius-pill);
    font-size: 0.8rem;
    font-weight: 700;
    letter-spacing: 0.015em;
    line-height: 1.3;
}

.m3-pill-low {
    background-color: var(--m3-low-container);
    color: var(--m3-on-low-container);
    border: 1px solid #B6DED1;
}

.m3-pill-moderate {
    background-color: var(--m3-mod-container);
    color: var(--m3-on-mod-container);
    border: 1px solid #EDD096;
}

.m3-pill-high {
    background-color: var(--m3-high-container);
    color: var(--m3-on-high-container);
    border: 1px solid #E9B4B1;
}

.m3-pill-unassessed {
    background-color: var(--m3-unassessed-container);
    color: var(--m3-on-unassessed-container);
    border: 1px solid var(--m3-outline-variant);
}

.m3-id-pill {
    display: inline-block;
    background-color: var(--m3-primary-container);
    color: var(--m3-on-primary-container);
    border: 1px solid #B7D8E3;
    border-radius: var(--m3-radius-pill);
    padding-block: 0.18rem;
    padding-inline: 0.68rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.84rem;
    font-weight: 700;
    font-variant-numeric: tabular-nums;
}

.m3-result-card {
    background-color: var(--m3-surface-lowest);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-xl);
    padding: 1.25rem 1.45rem;
    margin-block: 0.85rem 1rem;
    box-shadow: var(--m3-elev-2);
}

.m3-result-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 0.65rem;
    padding-block-end: 0.9rem;
    margin-block-end: 0.95rem;
    border-bottom: 1px solid var(--m3-outline-variant);
}

.m3-vitals-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(135px, 1fr));
    gap: 0.7rem;
    margin-block-end: 0.95rem;
}

.m3-vital-tile {
    background-color: var(--m3-surface-low);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-md);
    padding: 0.65rem 0.8rem;
}

.m3-vital-label {
    font-size: 0.72rem;
    font-weight: 700;
    color: var(--m3-on-surface-muted);
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.m3-vital-value {
    font-size: 1.08rem;
    font-weight: 700;
    color: var(--m3-on-surface);
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-variant-numeric: tabular-nums;
    margin-block-start: 0.15rem;
}

.m3-guidance {
    font-size: 0.92rem;
    color: var(--m3-on-surface-variant);
    line-height: 1.5;
    margin: 0;
}

.m3-chip-group {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-block-start: 0.35rem;
}

.m3-chip {
    display: inline-block;
    background-color: var(--m3-surface-container);
    color: var(--m3-on-surface-variant);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-pill);
    padding-block: 0.22rem;
    padding-inline: 0.7rem;
    font-size: 0.81rem;
    line-height: 1.3;
}

.m3-reason-list {
    margin: 0.25rem 0 0 0;
    padding-inline-start: 1.15rem;
    color: var(--m3-on-surface-variant);
    font-size: 0.9rem;
    line-height: 1.55;
}

.m3-reason-list li:not(:last-child) {
    margin-block-end: 0.28rem;
}

.m3-vital-hint {
    font-size: 0.76rem;
    color: var(--m3-on-surface-muted);
    margin: -0.35rem 0 0.35rem 0;
}

.m3-emergency {
    background-color: var(--m3-high-container);
    border: 1px solid #E5A5A2;
    border-left: 5px solid var(--m3-high-accent);
    border-radius: var(--m3-radius-lg);
    padding: 1rem 1.2rem;
    margin-block: 0.85rem 1rem;
    color: #5C1310;
    box-shadow: var(--m3-elev-1);
}

.m3-emergency h4 {
    margin: 0 0 0.35rem 0;
    font-size: 1rem;
    font-weight: 700;
    color: var(--m3-on-high-container);
}

.m3-emergency p {
    margin: 0 0 0.45rem 0;
    font-size: 0.9rem;
    line-height: 1.45;
}

.m3-emergency ul {
    margin: 0;
    padding-inline-start: 1.15rem;
    font-size: 0.88rem;
    line-height: 1.45;
}

.m3-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding-block: 0.15rem 0.85rem;
    margin-block-end: 0.7rem;
    border-bottom: 1px solid var(--m3-outline-variant);
}

.m3-brand-mark {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 2.35rem;
    height: 2.35rem;
    border-radius: var(--m3-radius-md);
    background-color: var(--m3-primary);
    color: #FFFFFF;
    flex-shrink: 0;
    box-shadow: 0 2px 8px rgba(11, 93, 122, 0.28);
}

.m3-brand-title {
    font-size: 0.98rem;
    font-weight: 700;
    color: var(--m3-on-surface);
    line-height: 1.2;
    letter-spacing: -0.01em;
}

.m3-brand-sub {
    font-size: 0.76rem;
    color: var(--m3-on-surface-muted);
    line-height: 1.3;
}

.m3-sidebar-note {
    background-color: var(--m3-surface-low);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-md);
    padding: 0.8rem 0.9rem;
    font-size: 0.8rem;
    color: var(--m3-on-surface-variant);
    line-height: 1.45;
    margin-block-start: 1.1rem;
}

.m3-sidebar-foot {
    font-size: 0.74rem;
    color: var(--m3-on-surface-muted);
    margin-block-start: 0.8rem;
    padding-block-start: 0.6rem;
    border-top: 1px solid var(--m3-outline-variant);
}

[data-testid="stSidebar"] {
    background-color: var(--m3-surface-lowest);
    border-inline-end: 1px solid var(--m3-outline-variant);
    box-shadow: 2px 0 18px rgba(15, 23, 42, 0.03);
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {
    border-radius: var(--m3-radius-pill);
    padding-block: 0.48rem;
    padding-inline: 0.85rem;
    margin-block: 0.14rem;
    font-weight: 500;
    transition: background-color 150ms var(--m3-ease), color 150ms var(--m3-ease);
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {
    background-color: var(--m3-surface-container);
}

[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {
    background-color: var(--m3-primary-container);
    color: var(--m3-on-primary-container);
    font-weight: 700;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--m3-surface-lowest);
    border-color: var(--m3-outline-variant);
    border-radius: var(--m3-radius-lg);
    box-shadow: var(--m3-elev-1);
}

[data-testid="stForm"] {
    background-color: var(--m3-surface-lowest);
    border: 1px solid var(--m3-outline-variant);
    border-radius: var(--m3-radius-xl);
    padding: 1.3rem 1.35rem 1rem 1.35rem;
    box-shadow: var(--m3-elev-2);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0.35rem;
    background-color: var(--m3-surface-container);
    border-radius: var(--m3-radius-pill);
    padding: 0.25rem;
    width: fit-content;
    max-width: 100%;
    flex-wrap: wrap;
    border: 1px solid var(--m3-outline-variant);
}

.stTabs [data-baseweb="tab"] {
    border-radius: var(--m3-radius-pill);
    padding-block: 0.4rem;
    padding-inline: 1rem;
    font-weight: 600;
    color: var(--m3-on-surface-variant);
}

.stTabs [aria-selected="true"] {
    background-color: var(--m3-surface-lowest);
    color: var(--m3-primary);
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.08);
}

.stTabs [data-baseweb="tab-highlight"] {
    display: none;
}

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    border-radius: var(--m3-radius-pill);
    font-weight: 600;
    transition: box-shadow 150ms var(--m3-ease), scale 120ms var(--m3-ease);
}

.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background-color: var(--m3-primary);
    border-color: var(--m3-primary);
}

.stButton > button[kind="primary"]:hover:not(:disabled),
.stFormSubmitButton > button[kind="primary"]:hover:not(:disabled) {
    background-color: var(--m3-primary-hover);
    box-shadow: var(--m3-elev-2);
}

.stButton > button:active:not(:disabled),
.stFormSubmitButton > button:active:not(:disabled),
.stDownloadButton > button:active:not(:disabled) {
    scale: 0.985;
}

:where(a, button, input, select, textarea, summary, [tabindex]):focus-visible {
    outline: 2px solid var(--m3-primary);
    outline-offset: 2px;
}

@media (prefers-reduced-motion: reduce) {
    .m3-kpi,
    [data-testid="stSidebar"] [data-testid="stSidebarNavLink"],
    .stButton > button,
    .stFormSubmitButton > button,
    .stDownloadButton > button {
        transition: none;
    }

    .m3-kpi:hover {
        translate: none;
    }
}

@media (forced-colors: active) {
    .m3-topbar,
    .m3-banner,
    .m3-card,
    .m3-kpi,
    .m3-pill,
    .m3-id-pill,
    .m3-result-card,
    .m3-vital-tile,
    .m3-chip,
    .m3-emergency,
    .m3-bar-track,
    .m3-sidebar-note {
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
            <div class="m3-brand">
                <div class="m3-brand-mark" aria-hidden="true">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round">
                        <line x1="12" y1="5" x2="12" y2="19"></line>
                        <line x1="5" y1="12" x2="19" y2="12"></line>
                    </svg>
                </div>
                <div>
                    <div class="m3-brand-title">Smart Patient Triage</div>
                    <div class="m3-brand-sub">Clinical Rule Prototype</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="m3-sidebar-note">
                <strong>Educational Notice:</strong> Applies configurable demonstration
                rules only. Does not diagnose conditions, recommend medications, or
                replace professional medical evaluation.
            </div>
            <div class="m3-sidebar-foot">
                Rule based demo | Fictional data only
            </div>
            """,
            unsafe_allow_html=True,
        )

    navigation.run()


main()
