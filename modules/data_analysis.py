from collections import Counter
from pathlib import Path

from matplotlib.ticker import MaxNLocator
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from modules.patient_manager import PatientManager


class DataAnalysis:
    PRIORITY_ORDER = ["Low", "Moderate", "High"]
    PRIORITY_COLORS = {
        "Low": "#1E7A63",
        "Moderate": "#B8730B",
        "High": "#B3261E",
    }
    ACCENT_COLOR = "#0B5D7A"
    SLATE_COLOR = "#475569"

    def __init__(self, patients_path=None, assessments_path=None):
        default_dir = Path(__file__).resolve().parent.parent / "data"
        self.patients_path = (
            Path(patients_path) if patients_path else default_dir / "patients.csv"
        )
        self.assessments_path = (
            Path(assessments_path)
            if assessments_path
            else default_dir / "assessments.csv"
        )
        self._apply_chart_theme()

    def _apply_chart_theme(self):
        sns.set_theme(style="whitegrid", font_scale=0.95)
        plt.rcParams.update(
            {
                "axes.edgecolor": "#CBD5E1",
                "axes.linewidth": 0.8,
                "grid.color": "#E2E8F0",
                "figure.facecolor": "#FFFFFF",
                "axes.facecolor": "#FFFFFF",
                "text.color": "#1E293B",
                "axes.labelcolor": "#334155",
                "xtick.color": "#475569",
                "ytick.color": "#475569",
            }
        )

    def _read_csv_safe(self, path, columns):
        if not path.exists() or path.stat().st_size == 0:
            return pd.DataFrame(columns=columns)
        try:
            df = pd.read_csv(path, dtype=str)
        except pd.errors.EmptyDataError:
            return pd.DataFrame(columns=columns)
        if df.empty:
            return pd.DataFrame(columns=columns)
        for col in columns:
            if col not in df.columns:
                df[col] = ""
        return df[columns].copy()

    def load_patients_df(self):
        df = self._read_csv_safe(self.patients_path, PatientManager.PATIENT_COLUMNS)
        if df.empty:
            return df
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        df["name"] = df["name"].fillna("").astype(str)
        df["gender"] = df["gender"].fillna("Unknown").astype(str)
        return df

    def load_assessments_df(self):
        df = self._read_csv_safe(
            self.assessments_path, PatientManager.ASSESSMENT_COLUMNS
        )
        if df.empty:
            return df
        numeric_cols = [
            "temperature_c",
            "systolic_bp",
            "diastolic_bp",
            "heart_rate",
            "risk_score",
        ]
        for col in numeric_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        for col in ("symptoms", "reasons", "emergency_alerts", "priority"):
            df[col] = df[col].fillna("").astype(str)
        df["has_emergency"] = df["emergency_alerts"].str.strip().ne("")
        return df

    def get_merged_df(self):
        patients_df = self.load_patients_df()
        assessments_df = self.load_assessments_df()
        if assessments_df.empty:
            merged_cols = list(PatientManager.ASSESSMENT_COLUMNS) + [
                "has_emergency",
                "name",
                "age",
                "gender",
            ]
            return pd.DataFrame(columns=merged_cols)
        if patients_df.empty:
            result = assessments_df.copy()
            result["name"] = "Unknown"
            result["age"] = np.nan
            result["gender"] = "Unknown"
            return result
        patient_subset = patients_df[["patient_id", "name", "age", "gender"]]
        return assessments_df.merge(patient_subset, on="patient_id", how="left")

    def filter_records(
        self,
        priorities=None,
        genders=None,
        age_range=None,
        score_range=None,
    ):
        df = self.get_merged_df()
        if df.empty:
            return df

        filtered = df.copy()
        if priorities is not None:
            filtered = filtered[filtered["priority"].isin(priorities)]
        if genders is not None:
            filtered = filtered[filtered["gender"].isin(genders)]
        if age_range is not None and len(age_range) == 2:
            low_age, high_age = age_range
            filtered = filtered[
                filtered["age"].notna()
                & (filtered["age"] >= low_age)
                & (filtered["age"] <= high_age)
            ]
        if score_range is not None and len(score_range) == 2:
            low_score, high_score = score_range
            filtered = filtered[
                filtered["risk_score"].notna()
                & (filtered["risk_score"] >= low_score)
                & (filtered["risk_score"] <= high_score)
            ]
        return filtered.reset_index(drop=True)

    def _safe_mean(self, series):
        values = pd.to_numeric(series, errors="coerce").dropna().to_numpy(dtype=float)
        if values.size == 0:
            return None
        return float(np.mean(values))

    def _safe_std(self, series):
        values = pd.to_numeric(series, errors="coerce").dropna().to_numpy(dtype=float)
        if values.size == 0:
            return None
        return float(np.std(values))

    def get_summary_metrics(self, df=None, patients_df=None):
        assessments_df = self.get_merged_df() if df is None else df
        active_patients_df = (
            self.load_patients_df() if patients_df is None else patients_df
        )

        priority_counts = (
            assessments_df["priority"].value_counts().to_dict()
            if not assessments_df.empty
            else {}
        )
        emergency_count = (
            int(assessments_df["has_emergency"].sum())
            if not assessments_df.empty and "has_emergency" in assessments_df.columns
            else 0
        )

        return {
            "total_patients": int(len(active_patients_df)),
            "total_assessments": int(len(assessments_df)),
            "low_count": int(priority_counts.get("Low", 0)),
            "moderate_count": int(priority_counts.get("Moderate", 0)),
            "high_count": int(priority_counts.get("High", 0)),
            "emergency_count": emergency_count,
            "average_age": self._safe_mean(active_patients_df["age"])
            if not active_patients_df.empty
            else None,
            "average_temperature": self._safe_mean(assessments_df["temperature_c"])
            if not assessments_df.empty
            else None,
            "average_heart_rate": self._safe_mean(assessments_df["heart_rate"])
            if not assessments_df.empty
            else None,
            "average_systolic_bp": self._safe_mean(assessments_df["systolic_bp"])
            if not assessments_df.empty
            else None,
            "average_diastolic_bp": self._safe_mean(assessments_df["diastolic_bp"])
            if not assessments_df.empty
            else None,
            "average_risk_score": self._safe_mean(assessments_df["risk_score"])
            if not assessments_df.empty
            else None,
            "std_temperature": self._safe_std(assessments_df["temperature_c"])
            if not assessments_df.empty
            else None,
            "std_heart_rate": self._safe_std(assessments_df["heart_rate"])
            if not assessments_df.empty
            else None,
        }

    def get_priority_distribution(self, df=None):
        target = self.load_assessments_df() if df is None else df
        total = len(target)
        counts = target["priority"].value_counts().to_dict() if total else {}

        rows = []
        for label in self.PRIORITY_ORDER:
            count = int(counts.get(label, 0))
            percentage = (count / total * 100.0) if total else 0.0
            rows.append(
                {
                    "priority": label,
                    "count": count,
                    "percentage": round(percentage, 1),
                }
            )
        return pd.DataFrame(rows)

    def get_symptom_frequency(self, df=None, top_n=10):
        target = self.load_assessments_df() if df is None else df
        if target.empty or "symptoms" not in target.columns:
            return pd.DataFrame(columns=["symptom", "count"])

        counter = Counter()
        for entry in target["symptoms"].fillna("").astype(str):
            for part in entry.split("; "):
                cleaned = part.strip()
                if cleaned:
                    counter[cleaned] += 1

        if not counter:
            return pd.DataFrame(columns=["symptom", "count"])

        rows = [
            {"symptom": symptom, "count": count}
            for symptom, count in counter.most_common(top_n)
        ]
        return pd.DataFrame(rows)

    def get_age_group_priority(self, df=None):
        target = self.get_merged_df() if df is None else df
        if target.empty or target["age"].dropna().empty:
            return pd.DataFrame(columns=["age_group"] + self.PRIORITY_ORDER)

        valid = target[target["age"].notna()].copy()
        bins = [-1, 17, 34, 49, 64, 120]
        labels = ["Under 18", "18 to 34", "35 to 49", "50 to 64", "65+"]
        valid["age_group"] = pd.cut(valid["age"], bins=bins, labels=labels)

        table = pd.crosstab(valid["age_group"], valid["priority"])
        for priority in self.PRIORITY_ORDER:
            if priority not in table.columns:
                table[priority] = 0
        table = table[self.PRIORITY_ORDER].reindex(labels, fill_value=0)
        return table.reset_index()

    def _empty_figure(self, message, figsize=(6.0, 3.6)):
        fig, ax = plt.subplots(figsize=figsize)
        ax.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            fontsize=10,
            color=self.SLATE_COLOR,
        )
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        fig.tight_layout()
        return fig

    def create_priority_chart(self, df=None):
        dist = self.get_priority_distribution(df)
        if dist["count"].sum() == 0:
            return self._empty_figure("No assessments recorded yet.")

        fig, ax = plt.subplots(figsize=(6.0, 3.8))
        colors = [self.PRIORITY_COLORS[label] for label in dist["priority"]]
        bars = ax.bar(dist["priority"], dist["count"], color=colors, width=0.55)

        max_count = max(int(dist["count"].max()), 1)
        ax.set_ylim(0, max_count * 1.25)
        ax.set_title("Assessment Priority Distribution", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Priority Category")
        ax.set_ylabel("Number of Assessments")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))

        for bar, (_, row) in zip(bars, dist.iterrows()):
            label = f"{int(row['count'])} ({row['percentage']:.1f}%)"
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max_count * 0.04,
                label,
                ha="center",
                va="bottom",
                fontsize=9,
                color="#1E293B",
            )

        sns.despine(ax=ax)
        fig.tight_layout()
        return fig

    def create_age_distribution_chart(self, patients_df=None):
        target = self.load_patients_df() if patients_df is None else patients_df
        if target.empty or target["age"].dropna().empty:
            return self._empty_figure("No patient age data available.")

        fig, ax = plt.subplots(figsize=(6.0, 3.8))
        sns.histplot(
            data=target.dropna(subset=["age"]),
            x="age",
            bins=min(8, max(3, int(target["age"].nunique()))),
            color=self.ACCENT_COLOR,
            edgecolor="#FFFFFF",
            ax=ax,
        )
        mean_age = self._safe_mean(target["age"])
        if mean_age is not None:
            ax.axvline(
                mean_age,
                color=self.PRIORITY_COLORS["High"],
                linestyle="--",
                linewidth=1.4,
                label=f"Mean: {mean_age:.1f} yrs",
            )
            ax.legend(frameon=False, fontsize=9)

        ax.set_title("Registered Patient Age Distribution", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Age (years)")
        ax.set_ylabel("Patients")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        sns.despine(ax=ax)
        fig.tight_layout()
        return fig

    def create_vitals_scatter_chart(self, df=None):
        target = self.load_assessments_df() if df is None else df
        if target.empty:
            return self._empty_figure("No assessment vitals available.")

        valid = target.dropna(subset=["temperature_c", "heart_rate"])
        if valid.empty:
            return self._empty_figure("No assessment vitals available.")

        fig, ax = plt.subplots(figsize=(6.0, 3.8))
        sns.scatterplot(
            data=valid,
            x="temperature_c",
            y="heart_rate",
            hue="priority",
            hue_order=self.PRIORITY_ORDER,
            palette=self.PRIORITY_COLORS,
            s=85,
            edgecolor="#FFFFFF",
            linewidth=0.8,
            ax=ax,
        )
        ax.set_title("Temperature vs Heart Rate by Priority", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Body Temperature (C)")
        ax.set_ylabel("Heart Rate (bpm)")
        ax.legend(title="Priority", frameon=True, edgecolor="#E2E8F0")
        sns.despine(ax=ax)
        fig.tight_layout()
        return fig

    def create_symptom_frequency_chart(self, df=None, top_n=10):
        freq = self.get_symptom_frequency(df, top_n=top_n)
        if freq.empty:
            return self._empty_figure("No symptoms recorded yet.")

        ordered = freq.sort_values(by="count", ascending=True)
        fig, ax = plt.subplots(figsize=(6.8, max(3.6, 0.42 * len(ordered) + 1.2)))
        bars = ax.barh(ordered["symptom"], ordered["count"], color=self.ACCENT_COLOR)
        ax.set_title("Most Frequent Reported Symptoms", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Occurrences")
        ax.set_ylabel("")
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))

        max_val = max(int(ordered["count"].max()), 1)
        ax.set_xlim(0, max_val * 1.18)
        for bar in bars:
            width = bar.get_width()
            ax.text(
                width + max_val * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{int(width)}",
                va="center",
                fontsize=9,
                color="#1E293B",
            )

        sns.despine(ax=ax)
        fig.tight_layout()
        return fig

    def create_blood_pressure_chart(self, df=None):
        target = self.load_assessments_df() if df is None else df
        if target.empty:
            return self._empty_figure("No blood pressure records available.")

        valid = target.dropna(subset=["systolic_bp", "diastolic_bp"])
        if valid.empty:
            return self._empty_figure("No blood pressure records available.")

        fig, ax = plt.subplots(figsize=(6.0, 3.8))
        sns.scatterplot(
            data=valid,
            x="diastolic_bp",
            y="systolic_bp",
            hue="priority",
            hue_order=self.PRIORITY_ORDER,
            palette=self.PRIORITY_COLORS,
            s=85,
            edgecolor="#FFFFFF",
            linewidth=0.8,
            ax=ax,
        )
        ax.set_title("Blood Pressure Readings by Priority", fontsize=12, fontweight="bold", pad=12)
        ax.set_xlabel("Diastolic BP (mmHg)")
        ax.set_ylabel("Systolic BP (mmHg)")
        ax.legend(title="Priority", frameon=True, edgecolor="#E2E8F0")
        sns.despine(ax=ax)
        fig.tight_layout()
        return fig
