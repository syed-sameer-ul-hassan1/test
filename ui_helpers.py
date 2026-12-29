import html

import streamlit as st


def render_header(title, subtitle, eyebrow=""):
    safe_title = html.escape(str(title))
    safe_subtitle = html.escape(str(subtitle))
    eyebrow_html = (
        f'<div class="m3-eyebrow">{html.escape(str(eyebrow))}</div>'
        if eyebrow
        else ""
    )
    st.markdown(
        f"""
        <header class="m3-topbar">
            {eyebrow_html}
            <h1>{safe_title}</h1>
            <p>{safe_subtitle}</p>
        </header>
        """,
        unsafe_allow_html=True,
    )


def render_notice(label, message):
    safe_label = html.escape(str(label))
    safe_message = html.escape(str(message))
    st.markdown(
        f"""
        <div class="m3-banner" role="note">
            <strong>{safe_label}:</strong> {safe_message}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_title(title, subtitle=""):
    safe_title = html.escape(str(title))
    sub_html = (
        f'<p class="m3-section-sub">{html.escape(str(subtitle))}</p>'
        if subtitle
        else ""
    )
    st.markdown(
        f"""
        <div class="m3-section-head">
            <h3 class="m3-section-title">{safe_title}</h3>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi(label, value, subtitle="", tone="primary"):
    allowed = {"primary", "low", "moderate", "high", "neutral"}
    safe_tone = tone if tone in allowed else "primary"
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_sub = html.escape(str(subtitle)) if subtitle else "&nbsp;"
    st.markdown(
        f"""
        <div class="m3-kpi m3-kpi-{safe_tone}">
            <div class="m3-kpi-label">{safe_label}</div>
            <div class="m3-kpi-value">{safe_value}</div>
            <div class="m3-kpi-sub">{safe_sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def priority_pill_html(label, tone=None):
    safe_label = html.escape(str(label))
    resolved = (tone or str(label)).strip().lower()
    if resolved not in {"low", "moderate", "high", "unassessed"}:
        resolved = "unassessed"
    return f'<span class="m3-pill m3-pill-{resolved}">{safe_label}</span>'


def render_priority_bar(counts, title="Priority Distribution"):
    total = sum(int(v) for v in counts.values())
    if total <= 0:
        return

    safe_title = html.escape(str(title))
    meta = (
        ("High", "high"),
        ("Moderate", "moderate"),
        ("Low", "low"),
        ("Unassessed", "unassessed"),
    )

    segments = []
    legend = []
    for label, key in meta:
        count = int(counts.get(label, 0))
        if label == "Unassessed" and count == 0:
            continue
        pct = (count / total) * 100.0
        if count > 0:
            segments.append(
                f'<div class="m3-bar-seg m3-seg-{key}" '
                f'style="width:{pct:.2f}%;" '
                f'title="{html.escape(label)}: {count} ({pct:.1f}%)"></div>'
            )
        legend.append(
            f'<span class="m3-legend-item">'
            f'<span class="m3-legend-swatch m3-seg-{key}" aria-hidden="true"></span>'
            f'{html.escape(label)} <strong class="mono-num">{count}</strong> ({pct:.1f}%)'
            f'</span>'
        )

    st.markdown(
        f"""
        <div class="m3-card m3-bar-card">
            <div class="m3-bar-head">
                <span class="m3-bar-title">{safe_title}</span>
                <span class="m3-bar-total">Total <strong class="mono-num">{total}</strong></span>
            </div>
            <div class="m3-bar-track" role="img" aria-label="{safe_title} across {total} entries">
                {''.join(segments)}
            </div>
            <div class="m3-legend">{''.join(legend)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
