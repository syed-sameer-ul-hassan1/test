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
        "Low": "#137333",
        "Moderate": "#B06000",
        "High": "#C5221F",
    }
    PRIORITY_TINTS = {
        "Low": "#CEEAD6",
        "Moderate": "#FEEFC3",
        "High": "#FAD2CF",
    }
    ACCENT_COLOR = "#0B57D0"
    ACCENT_LIGHT = "#7CACF8"
    TRACK_COLOR = "#EDF2FA"
    SLATE_COLOR = "#5F6368"
    INK_COLOR = "#1F1F1F"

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
        sns.set_theme(style="white", font_scale=0.95)
        plt.rcParams.update(
            {
                "axes.edgecolor": "#C4C7C5",
                "axes.linewidth": 0.8,
                "grid.color": "#E0E3E7",
                "grid.linestyle": "--",
                "grid.linewidth": 0.7,
                "figure.facecolor": "#FFFFFF",
                "axes.facecolor": "#FFFFFF",
                "text.color": self.INK_COLOR,
                "axes.labelcolor": "#444746",
                "xtick.color": self.SLATE_COLOR,
                "ytick.color": self.SLATE_COLOR,
                "axes.titlelocation": "left",
                "axes.titleweight": "bold",
                "axes.titlepad": 18,
            }
        )

    def _style_axes(self, ax, grid_axis="y"):
        ax.set_axisbelow(True)
        if grid_axis in ("x", "y", "both"):
            ax.grid(True, axis=grid_axis, color="#E0E3E7", linestyle="--", linewidth=0.7)
        else:
            ax.grid(False)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#C4C7C5")
        ax.spines["bottom"].set_color("#C4C7C5")

    def _set_header(self, ax, title, subtitle=""):
        ax.set_title(title, fontsize=12, fontweight="bold", loc="left", pad=22, color=self.INK_COLOR)
        if subtitle:
            ax.text(
                0.0,
                1.03,
                subtitle,
                transform=ax.transAxes,
                fontsize=8.8,
                color=self.SLATE_COLOR,
                ha="left",
                va="bottom",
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
        total = int(dist["count"].sum())
        if total == 0:
            return self._empty_figure("No assessments recorded yet.")

        ordered = dist.set_index("priority").reindex(["Low", "Moderate", "High"]).reset_index()
        fig, ax = plt.subplots(figsize=(6.4, 3.8))
        colors = [self.PRIORITY_COLORS[label] for label in ordered["priority"]]

        ax.barh(ordered["priority"], [total] * len(ordered), color=self.TRACK_COLOR, height=0.52, zorder=1)
        ax.barh(ordered["priority"], ordered["count"], color=colors, height=0.52, zorder=2)

        ax.set_xlim(0, total * 1.32)
        ax.set_xticks([])
        ax.tick_params(axis="y", length=0, pad=8)
        for tick_label in ax.get_yticklabels():
            tick_label.set_fontweight("bold")
            tick_label.set_color(self.INK_COLOR)

        for idx, row in ordered.iterrows():
            ax.text(
                total * 1.03,
                idx,
                f"{int(row['count'])}  ({row['percentage']:.1f}%)",
                va="center",
                ha="left",
                fontsize=9.5,
                fontweight="bold",
                color=self.INK_COLOR,
            )

        self._style_axes(ax, grid_axis=None)
        ax.spines["bottom"].set_visible(False)
        ax.spines["left"].set_visible(False)
        self._set_header(ax, "Assessments by priority", f"Share of {total} saved assessments")
        fig.tight_layout()
        return fig

    def create_age_distribution_chart(self, patients_df=None):
        target = self.load_patients_df() if patients_df is None else patients_df
        valid = target.dropna(subset=["age"]).copy()
        if valid.empty:
            return self._empty_figure("No patient age data available.")

        bins = [-1, 17, 34, 49, 64, 120]
        labels = ["Under 18", "18 to 34", "35 to 49", "50 to 64", "65+"]
        valid["age_group"] = pd.cut(valid["age"], bins=bins, labels=labels)
        counts = valid["age_group"].value_counts().reindex(labels, fill_value=0)

        fig, ax = plt.subplots(figsize=(6.4, 3.8))
        bars = ax.bar(labels, counts.values, color=self.ACCENT_COLOR, width=0.56, edgecolor="#FFFFFF", linewidth=0.8)

        max_count = max(int(counts.max()), 1)
        ax.set_ylim(0, max_count * 1.28)
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_ylabel("Patients")
        ax.tick_params(axis="x", length=0, pad=6)

        for bar, value in zip(bars, counts.values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height() + max_count * 0.04,
                f"{int(value)}",
                ha="center",
                va="bottom",
                fontsize=9.2,
                fontweight="bold" if value > 0 else "normal",
                color=self.INK_COLOR if value > 0 else self.SLATE_COLOR,
            )

        mean_age = self._safe_mean(valid["age"])
        min_age = int(valid["age"].min())
        max_age = int(valid["age"].max())
        subtitle = f"Mean: {mean_age:.1f} yrs  |  Range: {min_age} to {max_age} yrs"
        self._style_axes(ax, grid_axis="y")
        self._set_header(ax, "Patients by age group", subtitle)
        fig.tight_layout()
        return fig

    def create_vitals_scatter_chart(self, df=None):
        """Render average and range bars for temperature and heart rate by priority.

        Keeps the existing method name for compatibility with pages and tests.
        """
        target = self.load_assessments_df() if df is None else df
        if target.empty:
            return self._empty_figure("No assessment vitals available.")

        valid = target.dropna(subset=["temperature_c", "heart_rate"])
        if valid.empty:
            return self._empty_figure("No assessment vitals available.")

        fig, (ax_temp, ax_hr) = plt.subplots(1, 2, figsize=(6.4, 3.8))
        positions = np.arange(len(self.PRIORITY_ORDER))

        temp_min_all = float(valid["temperature_c"].min())
        temp_max_all = float(valid["temperature_c"].max())
        y_low = min(34.5, np.floor(temp_min_all - 0.6))
        y_high = max(40.8, np.ceil(temp_max_all + 0.8))

        ax_temp.axhline(37.5, color=self.SLATE_COLOR, linestyle="--", linewidth=0.9, zorder=1)
        ax_temp.text(
            len(self.PRIORITY_ORDER) - 0.48,
            37.58,
            "37.5 C",
            fontsize=7.6,
            color=self.SLATE_COLOR,
            ha="right",
            va="bottom",
        )

        for idx, priority in enumerate(self.PRIORITY_ORDER):
            group = valid[valid["priority"] == priority]["temperature_c"].dropna()
            if group.empty:
                continue
            t_min, t_max, t_mean = float(group.min()), float(group.max()), float(group.mean())
            span = max(t_max - t_min, 0.12)
            bottom = t_min if t_max > t_min else t_mean - 0.06
            ax_temp.bar(
                idx,
                span,
                bottom=bottom,
                width=0.46,
                color=self.PRIORITY_TINTS[priority],
                edgecolor=self.PRIORITY_COLORS[priority],
                linewidth=1.3,
                zorder=2,
            )
            ax_temp.plot(
                [idx - 0.25, idx + 0.25],
                [t_mean, t_mean],
                color=self.PRIORITY_COLORS[priority],
                linewidth=2.5,
                solid_capstyle="butt",
                zorder=3,
            )
            ax_temp.text(
                idx,
                (bottom + span) + (y_high - y_low) * 0.04,
                f"{t_mean:.1f}",
                ha="center",
                va="bottom",
                fontsize=8.6,
                fontweight="bold",
                color=self.INK_COLOR,
            )

        ax_temp.set_ylim(y_low, y_high)
        ax_temp.set_xticks(positions)
        ax_temp.set_xticklabels(self.PRIORITY_ORDER)
        ax_temp.set_ylabel("Celsius (C)")
        ax_temp.tick_params(axis="x", length=0, pad=6)
        self._style_axes(ax_temp, grid_axis="y")
        self._set_header(ax_temp, "Temp range & avg", "Bar: min to max, line: avg")

        hr_max_all = float(valid["heart_rate"].max())
        ax_hr.axhline(100, color=self.SLATE_COLOR, linestyle="--", linewidth=0.9, zorder=1)
        ax_hr.text(
            len(self.PRIORITY_ORDER) - 0.48,
            102.5,
            "100 bpm",
            fontsize=7.6,
            color=self.SLATE_COLOR,
            ha="right",
            va="bottom",
        )

        for idx, priority in enumerate(self.PRIORITY_ORDER):
            group = valid[valid["priority"] == priority]["heart_rate"].dropna()
            if group.empty:
                continue
            hr_min, hr_max, hr_mean = float(group.min()), float(group.max()), float(group.mean())
            ax_hr.bar(
                idx,
                hr_mean,
                width=0.5,
                color=self.PRIORITY_COLORS[priority],
                alpha=0.88,
                edgecolor="#FFFFFF",
                linewidth=0.6,
                zorder=2,
            )
            if hr_max > hr_min:
                ax_hr.plot([idx, idx], [hr_min, hr_max], color=self.INK_COLOR, linewidth=1.2, zorder=3)
                ax_hr.plot([idx - 0.08, idx + 0.08], [hr_min, hr_min], color=self.INK_COLOR, linewidth=1.2, zorder=3)
                ax_hr.plot([idx - 0.08, idx + 0.08], [hr_max, hr_max], color=self.INK_COLOR, linewidth=1.2, zorder=3)
            label_y = max(hr_mean, hr_max) + max(hr_max_all, 110) * 0.04
            ax_hr.text(
                idx,
                label_y,
                f"{hr_mean:.0f}",
                ha="center",
                va="bottom",
                fontsize=8.6,
                fontweight="bold",
                color=self.INK_COLOR,
            )

        ax_hr.set_ylim(0, max(hr_max_all, 110) * 1.24)
        ax_hr.set_xticks(positions)
        ax_hr.set_xticklabels(self.PRIORITY_ORDER)
        ax_hr.set_ylabel("bpm")
        ax_hr.tick_params(axis="x", length=0, pad=6)
        self._style_axes(ax_hr, grid_axis="y")
        self._set_header(ax_hr, "Heart rate avg", "Bars: avg, whiskers: min to max")

        fig.tight_layout(w_pad=2.2)
        return fig

    def create_symptom_frequency_chart(self, df=None, top_n=10):
        freq = self.get_symptom_frequency(df, top_n=top_n)
        if freq.empty:
            return self._empty_figure("No symptoms recorded yet.")

        ordered = freq.sort_values(by="count", ascending=True).reset_index(drop=True)
        max_val = max(int(ordered["count"].max()), 1)
        fig, ax = plt.subplots(figsize=(6.8, max(3.6, 0.44 * len(ordered) + 1.35)))

        ax.barh(ordered["symptom"], [max_val] * len(ordered), color=self.TRACK_COLOR, height=0.56, zorder=1)
        ax.barh(ordered["symptom"], ordered["count"], color=self.ACCENT_COLOR, height=0.56, zorder=2)

        ax.set_xlim(0, max_val * 1.18)
        ax.set_xticks([])
        ax.tick_params(axis="y", length=0, pad=8)
        for idx, row in ordered.iterrows():
            ax.text(
                max_val * 1.03,
                idx,
                f"{int(row['count'])}",
                va="center",
                ha="left",
                fontsize=9.2,
                fontweight="bold",
                color=self.INK_COLOR,
            )

        self._style_axes(ax, grid_axis=None)
        ax.spines["bottom"].set_visible(False)
        ax.spines["left"].set_visible(False)
        self._set_header(ax, "Most reported symptoms", f"Top {len(ordered)} recorded symptoms")
        fig.tight_layout()
        return fig

    def create_blood_pressure_chart(self, df=None):
        """Render grouped average systolic and diastolic blood pressure bars by priority."""
        target = self.load_assessments_df() if df is None else df
        if target.empty:
            return self._empty_figure("No blood pressure records available.")

        valid = target.dropna(subset=["systolic_bp", "diastolic_bp"])
        if valid.empty:
            return self._empty_figure("No blood pressure records available.")

        sys_means = []
        dia_means = []
        for priority in self.PRIORITY_ORDER:
            group = valid[valid["priority"] == priority]
            sys_means.append(float(group["systolic_bp"].mean()) if not group.empty else 0.0)
            dia_means.append(float(group["diastolic_bp"].mean()) if not group.empty else 0.0)

        x = np.arange(len(self.PRIORITY_ORDER))
        width = 0.34
        max_bp = max(max(sys_means), 150.0)

        fig, ax = plt.subplots(figsize=(6.4, 3.8))
        ax.axhline(140, color=self.PRIORITY_COLORS["High"], linestyle="--", linewidth=0.9, alpha=0.65, zorder=1)
        ax.text(
            len(self.PRIORITY_ORDER) - 0.52,
            142.5,
            "High sys: 140",
            fontsize=7.6,
            color=self.PRIORITY_COLORS["High"],
            ha="right",
            va="bottom",
        )
        ax.axhline(90, color=self.SLATE_COLOR, linestyle="--", linewidth=0.9, alpha=0.65, zorder=1)
        ax.text(
            len(self.PRIORITY_ORDER) - 0.52,
            92.5,
            "High dia: 90",
            fontsize=7.6,
            color=self.SLATE_COLOR,
            ha="right",
            va="bottom",
        )

        sys_bars = ax.bar(x - width / 2, sys_means, width, label="Systolic", color=self.ACCENT_COLOR, zorder=2)
        dia_bars = ax.bar(x + width / 2, dia_means, width, label="Diastolic", color=self.ACCENT_LIGHT, zorder=2)

        for bar, value in zip(sys_bars, sys_means):
            if value > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    value + max_bp * 0.025,
                    f"{value:.0f}",
                    ha="center",
                    va="bottom",
                    fontsize=8.8,
                    fontweight="bold",
                    color=self.INK_COLOR,
                )
        for bar, value in zip(dia_bars, dia_means):
            if value > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    value + max_bp * 0.025,
                    f"{value:.0f}",
                    ha="center",
                    va="bottom",
                    fontsize=8.8,
                    fontweight="bold",
                    color=self.INK_COLOR,
                )

        ax.set_ylim(0, max_bp * 1.24)
        ax.set_xticks(x)
        ax.set_xticklabels(self.PRIORITY_ORDER)
        ax.set_ylabel("mmHg")
        ax.tick_params(axis="x", length=0, pad=6)
        ax.legend(frameon=False, ncol=2, loc="upper left", fontsize=8.8)

        self._style_axes(ax, grid_axis="y")
        self._set_header(ax, "Average blood pressure by priority", "Mean systolic and diastolic readings (mmHg)")
        fig.tight_layout()
        return fig
