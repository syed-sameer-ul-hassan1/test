import html

import streamlit as st


def render_header(title, subtitle):
    safe_title = html.escape(str(title))
    safe_subtitle = html.escape(str(subtitle))
    st.markdown(
        f"""
        <header class="page-head">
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
        <div class="inline-notice" role="note">
            <strong>{safe_label}:</strong> {safe_message}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi(label, value, subtitle="", tone="default"):
    allowed = {"default", "low", "moderate", "high"}
    safe_tone = tone if tone in allowed else "default"
    safe_label = html.escape(str(label))
    safe_value = html.escape(str(value))
    safe_sub = html.escape(str(subtitle)) if subtitle else "&nbsp;"
    value_cls = f" stat-val-{safe_tone}" if safe_tone != "default" else ""
    st.markdown(
        f"""
        <div class="stat-card">
            <div class="stat-label">{safe_label}</div>
            <div class="stat-value{value_cls}">{safe_value}</div>
            <div class="stat-sub">{safe_sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def priority_pill_html(label, tone=None):
    safe_label = html.escape(str(label))
    resolved = (tone or str(label)).strip().lower()
    if resolved not in {"low", "moderate", "high", "unassessed"}:
        resolved = "unassessed"
    return f'<span class="status-pill status-{resolved}">{safe_label}</span>'
