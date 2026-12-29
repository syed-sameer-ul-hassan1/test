import matplotlib.pyplot as plt
import streamlit as st

from modules.data_analysis import DataAnalysis
from ui_helpers import render_header, render_kpi


def format_metric(value, unit="", decimals=1):
    if value is None:
        return "N/A"
    return f"{value:.{decimals}f}{unit}"


def render():
    render_header(
        title="Analytics",
        subtitle="Charts and summary stats filtered by points, priority, age, and gender.",
    )

    analyzer = DataAnalysis()
    patients_df = analyzer.load_patients_df()
    merged_df = analyzer.get_merged_df()

    if merged_df.empty:
        st.info("No assessment data yet. Register patients and save assessments first.")
        return

    with st.container(border=True):
        fc1, fc2, fc3, fc4, fc5 = st.columns([1.3, 1.2, 1.3, 0.9, 0.9], vertical_alignment="bottom")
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
                        "Age range",
                        min_value=min_age,
                        max_value=max_age,
                        value=(min_age, max_age),
                    )
            else:
                age_range = None
        score_values = merged_df["risk_score"].dropna()
        if not score_values.empty:
            min_score = int(score_values.min())
            max_score = int(score_values.max())
            if min_score == max_score:
                score_range = (min_score, max_score)
                with fc4:
                    st.caption(f"Points: {min_score}")
            else:
                with fc4:
                    min_pts = st.number_input(
                        "Min points",
                        min_value=min_score,
                        max_value=max_score,
                        value=min_score,
                        step=1,
                        key="analytics_min_pts",
                    )
                with fc5:
                    max_pts = st.number_input(
                        "Max points",
                        min_value=min_score,
                        max_value=max_score,
                        value=max_score,
                        step=1,
                        key="analytics_max_pts",
                    )
                score_range = (int(min_pts), int(max_pts))
        else:
            score_range = None

    if score_range is not None and score_range[0] > score_range[1]:
        st.warning("Min points cannot be greater than max points.")
        return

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

    st.subheader("Summary statistics")
    st.caption(
        f"{metrics['total_assessments']} assessments across {metrics['total_patients']} patients (NumPy and Pandas)."
    )
    s1, s2, s3, s4, s5 = st.columns(5)
    with s1:
        render_kpi("Average age", format_metric(metrics["average_age"], " yrs"), "Filtered patients")
    with s2:
        temp_sub = (
            f"SD {metrics['std_temperature']:.2f} C"
            if metrics["std_temperature"] is not None
            else "No spread"
        )
        render_kpi("Average temp", format_metric(metrics["average_temperature"], " C"), temp_sub)
    with s3:
        hr_sub = (
            f"SD {metrics['std_heart_rate']:.1f} bpm"
            if metrics["std_heart_rate"] is not None
            else "No spread"
        )
        render_kpi("Average HR", format_metric(metrics["average_heart_rate"], " bpm"), hr_sub)
    with s4:
        avg_bp = (
            f"{metrics['average_systolic_bp']:.0f}/{metrics['average_diastolic_bp']:.0f}"
            if metrics["average_systolic_bp"] is not None
            and metrics["average_diastolic_bp"] is not None
            else "N/A"
        )
        render_kpi("Average BP", avg_bp, "mmHg")
    with s5:
        pts_sub = (
            f"{int(filtered_df['risk_score'].min())} to {int(filtered_df['risk_score'].max())} pts"
            if not filtered_df["risk_score"].dropna().empty
            else "Demo points"
        )
        render_kpi("Average points", format_metric(metrics["average_risk_score"], "", 2), pts_sub)

    tab_overview, tab_vitals, tab_symptoms, tab_data = st.tabs(
        ["Priority and age", "Vitals", "Symptoms", "Table"]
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
            st.markdown("**Priority breakdown**")
            st.dataframe(analyzer.get_priority_distribution(filtered_df), hide_index=True)
        with tbl_right:
            st.markdown("**Age group by priority**")
            st.dataframe(analyzer.get_age_group_priority(filtered_df), hide_index=True)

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
        sorted_table = (
            filtered_df[existing_cols]
            .sort_values(
                by=["risk_score", "assessment_date"],
                ascending=[False, False],
            )
            .reset_index(drop=True)
        )
        sorted_table.insert(0, "Rank", range(1, len(sorted_table) + 1))
        st.dataframe(
            sorted_table,
            hide_index=True,
            column_config={
                "Rank": st.column_config.NumberColumn(format="%d"),
                "age": st.column_config.NumberColumn("Age", format="%d"),
                "temperature_c": st.column_config.NumberColumn("Temp (C)", format="%.1f"),
                "systolic_bp": st.column_config.NumberColumn("Systolic", format="%d"),
                "diastolic_bp": st.column_config.NumberColumn("Diastolic", format="%d"),
                "heart_rate": st.column_config.NumberColumn("Heart rate", format="%d"),
                "risk_score": st.column_config.NumberColumn("Points", format="%d pts"),
            },
        )

        st.download_button(
            label="Export CSV",
            data=sorted_table.to_csv(index=False).encode("utf-8"),
            file_name="filtered_triage_records.csv",
            mime="text/csv",
        )


render()
