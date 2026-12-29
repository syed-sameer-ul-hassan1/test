import matplotlib.pyplot as plt
import streamlit as st

from modules.data_analysis import DataAnalysis


def format_metric(value, unit="", decimals=1):
    if value is None:
        return "N/A"
    return f"{value:.{decimals}f}{unit}"


def render():
    st.markdown(
        """
        <div class="triage-header">
            <h1>Analytics</h1>
            <p>Descriptive statistics and visualizations computed with Pandas, NumPy, Matplotlib, and Seaborn.</p>
        </div>
        """,
        unsafe_allow_html=True,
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

    st.markdown("#### Filter Records")
    filter_col1, filter_col2, filter_col3 = st.columns(3)
    with filter_col1:
        selected_priorities = st.multiselect(
            "Priority",
            options=analyzer.PRIORITY_ORDER,
            default=analyzer.PRIORITY_ORDER,
        )
    with filter_col2:
        available_genders = sorted(
            {g for g in merged_df["gender"].dropna().astype(str).tolist() if g}
        )
        selected_genders = st.multiselect(
            "Gender",
            options=available_genders,
            default=available_genders,
        )
    with filter_col3:
        age_values = merged_df["age"].dropna()
        if not age_values.empty:
            min_age = int(age_values.min())
            max_age = int(age_values.max())
            if min_age == max_age:
                age_range = (min_age, max_age)
                st.caption(f"Age filter: {min_age} years (single age in dataset)")
            else:
                age_range = st.slider(
                    "Age Range",
                    min_value=min_age,
                    max_value=max_age,
                    value=(min_age, max_age),
                )
        else:
            age_range = None

    filtered_df = analyzer.filter_records(
        priorities=selected_priorities,
        genders=selected_genders,
        age_range=age_range,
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

    st.markdown("#### Summary Statistics (NumPy and Pandas)")
    s1, s2, s3, s4, s5 = st.columns(5)
    s1.metric("Average Age", format_metric(metrics["average_age"], " yrs"))
    s2.metric(
        "Average Temp",
        format_metric(metrics["average_temperature"], " C"),
        delta=f"SD {metrics['std_temperature']:.2f}"
        if metrics["std_temperature"] is not None
        else None,
        delta_color="off",
    )
    s3.metric(
        "Average Heart Rate",
        format_metric(metrics["average_heart_rate"], " bpm"),
        delta=f"SD {metrics['std_heart_rate']:.1f}"
        if metrics["std_heart_rate"] is not None
        else None,
        delta_color="off",
    )
    avg_bp = (
        f"{metrics['average_systolic_bp']:.0f}/{metrics['average_diastolic_bp']:.0f}"
        if metrics["average_systolic_bp"] is not None
        and metrics["average_diastolic_bp"] is not None
        else "N/A"
    )
    s4.metric("Average BP", avg_bp, delta="mmHg", delta_color="off")
    s5.metric("Average Risk Score", format_metric(metrics["average_risk_score"], "", 2))

    tab_overview, tab_vitals, tab_symptoms, tab_data = st.tabs(
        ["Priority and Age", "Vitals Correlations", "Symptoms", "Filtered Table"]
    )

    with tab_overview:
        left, right = st.columns(2)
        with left:
            fig_priority = analyzer.create_priority_chart(filtered_df)
            st.pyplot(fig_priority)
            plt.close(fig_priority)
        with right:
            fig_age = analyzer.create_age_distribution_chart(filtered_patients_df)
            st.pyplot(fig_age)
            plt.close(fig_age)

        st.markdown("##### Priority Breakdown Table")
        st.dataframe(analyzer.get_priority_distribution(filtered_df), hide_index=True)

        st.markdown("##### Age Group by Priority")
        st.dataframe(analyzer.get_age_group_priority(filtered_df), hide_index=True)

    with tab_vitals:
        left, right = st.columns(2)
        with left:
            fig_scatter = analyzer.create_vitals_scatter_chart(filtered_df)
            st.pyplot(fig_scatter)
            plt.close(fig_scatter)
        with right:
            fig_bp = analyzer.create_blood_pressure_chart(filtered_df)
            st.pyplot(fig_bp)
            plt.close(fig_bp)

    with tab_symptoms:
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
        st.dataframe(filtered_df[existing_cols], hide_index=True)

        csv_bytes = filtered_df[existing_cols].to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Records CSV",
            data=csv_bytes,
            file_name="filtered_triage_records.csv",
            mime="text/csv",
        )


render()
