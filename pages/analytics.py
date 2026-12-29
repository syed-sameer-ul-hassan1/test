import matplotlib.pyplot as plt
import streamlit as st

from modules.data_analysis import DataAnalysis
from ui_helpers import render_header, render_kpi, render_section_title


def format_metric(value, unit="", decimals=1):
    if value is None:
        return "N/A"
    return f"{value:.{decimals}f}{unit}"


def render():
    render_header(
        title="Analytics",
        subtitle="Descriptive statistics and charts filtered by risk points, priority, gender, and age.",
        eyebrow="Insights",
    )

    analyzer = DataAnalysis()
    patients_df = analyzer.load_patients_df()
    merged_df = analyzer.get_merged_df()

    if merged_df.empty:
        st.info(
            "No assessment data is available for analytics yet. Register fictional "
            "patients and save assessments to generate charts."
        )
        return

    with st.container(border=True):
        st.markdown("**Filter Records**")
        fc1, fc2, fc3, fc4 = st.columns([1.4, 1.3, 1.3, 1.5])
        with fc1:
            selected_priorities = st.multiselect(
                "Priority",
                options=analyzer.PRIORITY_ORDER,
                default=analyzer.PRIORITY_ORDER,
            )
        with fc2:
            available_genders = sorted(
                {g for g in merged_df["gender"].dropna().astype(str).tolist() if g}
            )
            selected_genders = st.multiselect(
                "Gender",
                options=available_genders,
                default=available_genders,
            )
        with fc3:
            age_values = merged_df["age"].dropna()
            if not age_values.empty:
                min_age = int(age_values.min())
                max_age = int(age_values.max())
                if min_age == max_age:
                    age_range = (min_age, max_age)
                    st.caption(f"Age: {min_age} yrs")
                else:
                    age_range = st.slider(
                        "Age Range",
                        min_value=min_age,
                        max_value=max_age,
                        value=(min_age, max_age),
                    )
            else:
                age_range = None
        with fc4:
            score_values = merged_df["risk_score"].dropna()
            if not score_values.empty:
                min_score = int(score_values.min())
                max_score = int(score_values.max())
                if min_score == max_score:
                    score_range = (min_score, max_score)
                    st.caption(f"Risk points: {min_score} pts")
                else:
                    score_range = st.slider(
                        "Risk Points Range",
                        min_value=min_score,
                        max_value=max_score,
                        value=(min_score, max_score),
                    )
            else:
                score_range = None

    filtered_df = analyzer.filter_records(
        priorities=selected_priorities,
        genders=selected_genders,
        age_range=age_range,
        score_range=score_range,
    )

    if filtered_df.empty:
        st.warning("No records match the selected filters.")
        return

    filtered_patient_ids = set(filtered_df["patient_id"].tolist())
    filtered_patients_df = patients_df[
        patients_df["patient_id"].isin(filtered_patient_ids)
    ]
    metrics = analyzer.get_summary_metrics(
        df=filtered_df,
        patients_df=filtered_patients_df,
    )

    render_section_title(
        "Summary Statistics",
        f"{metrics['total_assessments']} matching assessments across {metrics['total_patients']} patients (NumPy and Pandas).",
    )
    s1, s2, s3, s4, s5 = st.columns(5)
    with s1:
        render_kpi("Average Age", format_metric(metrics["average_age"], " yrs"), "Filtered patients")
    with s2:
        temp_sub = (
            f"SD {metrics['std_temperature']:.2f} C"
            if metrics["std_temperature"] is not None
            else "No spread data"
        )
        render_kpi("Average Temp", format_metric(metrics["average_temperature"], " C"), temp_sub)
    with s3:
        hr_sub = (
            f"SD {metrics['std_heart_rate']:.1f} bpm"
            if metrics["std_heart_rate"] is not None
            else "No spread data"
        )
        render_kpi("Average HR", format_metric(metrics["average_heart_rate"], " bpm"), hr_sub)
    with s4:
        avg_bp = (
            f"{metrics['average_systolic_bp']:.0f}/{metrics['average_diastolic_bp']:.0f}"
            if metrics["average_systolic_bp"] is not None
            and metrics["average_diastolic_bp"] is not None
            else "N/A"
        )
        render_kpi("Average BP", avg_bp, "Systolic / diastolic mmHg")
    with s5:
        pts_sub = (
            f"Range {int(filtered_df['risk_score'].min())} to {int(filtered_df['risk_score'].max())} pts"
            if not filtered_df["risk_score"].dropna().empty
            else "Demo rule points"
        )
        render_kpi("Avg Risk Points", format_metric(metrics["average_risk_score"], "", 2), pts_sub)

    tab_overview, tab_vitals, tab_symptoms, tab_data = st.tabs(
        ["Priority and Age", "Vitals Correlations", "Symptoms", "Filtered Table"]
    )

    with tab_overview:
        left, right = st.columns(2)
        with left:
            with st.container(border=True):
                fig_priority = analyzer.create_priority_chart(filtered_df)
                st.pyplot(fig_priority)
                plt.close(fig_priority)
        with right:
            with st.container(border=True):
                fig_age = analyzer.create_age_distribution_chart(filtered_patients_df)
                st.pyplot(fig_age)
                plt.close(fig_age)

        tbl_left, tbl_right = st.columns(2)
        with tbl_left:
            st.markdown("**Priority Breakdown Table**")
            with st.container(border=True):
                st.dataframe(
                    analyzer.get_priority_distribution(filtered_df),
                    hide_index=True,
                )
        with tbl_right:
            st.markdown("**Age Group by Priority**")
            with st.container(border=True):
                st.dataframe(
                    analyzer.get_age_group_priority(filtered_df),
                    hide_index=True,
                )

    with tab_vitals:
        left, right = st.columns(2)
        with left:
            with st.container(border=True):
                fig_scatter = analyzer.create_vitals_scatter_chart(filtered_df)
                st.pyplot(fig_scatter)
                plt.close(fig_scatter)
        with right:
            with st.container(border=True):
                fig_bp = analyzer.create_blood_pressure_chart(filtered_df)
                st.pyplot(fig_bp)
                plt.close(fig_bp)

    with tab_symptoms:
        with st.container(border=True):
            fig_sym = analyzer.create_symptom_frequency_chart(filtered_df, top_n=10)
            st.pyplot(fig_sym)
            plt.close(fig_sym)

        sym_table = analyzer.get_symptom_frequency(filtered_df, top_n=20)
        if not sym_table.empty:
            st.markdown("**Symptom Frequency Table**")
            with st.container(border=True):
                st.dataframe(sym_table, hide_index=True)

    with tab_data:
        display_cols = [
            "assessment_id",
            "patient_id",
            "name",
            "age",
            "gender",
            "temperature_c",
            "systolic_bp",
            "diastolic_bp",
            "heart_rate",
            "risk_score",
            "priority",
            "symptoms",
            "assessment_date",
        ]
        existing_cols = [col for col in display_cols if col in filtered_df.columns]
        sorted_table = filtered_df[existing_cols].sort_values(
            by=["risk_score", "assessment_date"],
            ascending=[False, False],
        )
        with st.container(border=True):
            st.dataframe(
                sorted_table,
                hide_index=True,
                column_config={
                    "age": st.column_config.NumberColumn("Age", format="%d"),
                    "temperature_c": st.column_config.NumberColumn("Temp (C)", format="%.1f"),
                    "systolic_bp": st.column_config.NumberColumn("Systolic", format="%d"),
                    "diastolic_bp": st.column_config.NumberColumn("Diastolic", format="%d"),
                    "heart_rate": st.column_config.NumberColumn("Heart Rate", format="%d"),
                    "risk_score": st.column_config.NumberColumn("Points", format="%d"),
                },
            )

        csv_bytes = sorted_table.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Records CSV",
            data=csv_bytes,
            file_name="filtered_triage_records.csv",
            mime="text/csv",
        )


render()
