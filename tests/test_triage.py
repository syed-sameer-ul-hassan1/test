import tempfile
import unittest
from pathlib import Path

from modules.assessment import Assessment
from modules.patient import Patient
from modules.patient_manager import PatientManager
from modules.risk_analyzer import RiskAnalyzer

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    import numpy as np
    import seaborn as sns
    from modules.data_analysis import DataAnalysis
    HAS_ANALYTICS_LIBS = True
except ImportError:
    HAS_ANALYTICS_LIBS = False


class TestPatient(unittest.TestCase):
    def test_valid_patient_and_normalization(self):
        patient = Patient(" P001 ", " Sara Ahmed ", 28, "female")
        self.assertEqual(patient.patient_id, "P001")
        self.assertEqual(patient.name, "Sara Ahmed")
        self.assertEqual(patient.age, 28)
        self.assertEqual(patient.gender, "Female")
        self.assertIn("P001", str(patient))

    def test_invalid_inputs_raise_value_error(self):
        invalid_cases = [
            ("", "Test User", 20, "Male"),
            ("P002", "   ", 20, "Male"),
            ("P002", "Test User", True, "Male"),
            ("P002", "Test User", -1, "Male"),
            ("P002", "Test User", 121, "Male"),
            ("P002", "Test User", 30.5, "Male"),
            ("P002", "Test User", 20, "Invalid"),
        ]
        for args in invalid_cases:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    Patient(*args)

    def test_atomic_update_details(self):
        patient = Patient("P001", "Ali Raza", 34, "Male")
        with self.assertRaises(ValueError):
            patient.update_details(name="Changed Name", age=200)
        self.assertEqual(patient.name, "Ali Raza")
        self.assertEqual(patient.age, 34)

        patient.update_details(name="Ali Raza Khan", age=35, gender="Other")
        self.assertEqual(patient.name, "Ali Raza Khan")
        self.assertEqual(patient.age, 35)
        self.assertEqual(patient.gender, "Other")

    def test_from_dict_round_trip(self):
        original = Patient("P009", "Hina Tariq", 42, "Female", "2026-12-01 10:00:00")
        rebuilt = Patient.from_dict(original.get_details())
        self.assertEqual(rebuilt.get_details(), original.get_details())


class TestAssessment(unittest.TestCase):
    def test_valid_assessment_csv_round_trip(self):
        assessment = Assessment(
            assessment_id="A001",
            patient_id="P001",
            temperature_c=37.2,
            systolic_bp=120,
            diastolic_bp=80,
            heart_rate=74,
            symptoms=["Mild body aches", "mild body aches", "Runny nose"],
            risk_score=2,
            priority="Low",
            reasons=["Reported symptom: Mild body aches (+1 demonstration point)."],
            emergency_alerts=[],
            assessment_date="2026-12-20 09:30:00",
        )
        self.assertEqual(assessment.symptoms, ["Mild body aches", "Runny nose"])
        self.assertFalse(assessment.has_emergency_alert())

        csv_row = assessment.to_csv_dict()
        rebuilt = Assessment.from_dict(csv_row)
        self.assertEqual(rebuilt.get_details(), assessment.get_details())

    def test_invalid_vitals_raise_value_error(self):
        cases = [
            dict(temperature_c=29.0, systolic_bp=120, diastolic_bp=80, heart_rate=70),
            dict(temperature_c=46.0, systolic_bp=120, diastolic_bp=80, heart_rate=70),
            dict(temperature_c=36.8, systolic_bp=80, diastolic_bp=80, heart_rate=70),
            dict(temperature_c=36.8, systolic_bp=120, diastolic_bp=130, heart_rate=70),
            dict(temperature_c=36.8, systolic_bp=120, diastolic_bp=80, heart_rate=10),
            dict(temperature_c=36.8, systolic_bp=True, diastolic_bp=80, heart_rate=70),
        ]
        for vitals in cases:
            with self.subTest(vitals=vitals):
                with self.assertRaises(ValueError):
                    Assessment(
                        assessment_id="A002",
                        patient_id="P001",
                        **vitals,
                    )

    def test_invalid_priority_and_negative_score(self):
        with self.assertRaises(ValueError):
            Assessment("A003", "P001", 36.8, 120, 80, 75, risk_score=-1)
        with self.assertRaises(ValueError):
            Assessment("A003", "P001", 36.8, 120, 80, 75, priority="Urgent")


class TestRiskAnalyzer(unittest.TestCase):
    def setUp(self):
        self.analyzer = RiskAnalyzer()

    def test_baseline_low_priority(self):
        result = self.analyzer.assess(
            "A001", "P001", 36.8, 118, 76, 72, symptoms=[], patient_age=30
        )
        self.assertEqual(result.risk_score, 0)
        self.assertEqual(result.priority, "Low")
        self.assertFalse(result.has_emergency_alert())
        guidance = self.analyzer.get_priority_guidance(result.priority, False)
        self.assertIn("does not mean the person is medically safe", guidance)

    def test_moderate_priority_boundary(self):
        result = self.analyzer.assess(
            "A002",
            "P001",
            38.0,
            122,
            78,
            80,
            symptoms=["Fatigue or weakness"],
            patient_age=28,
        )
        self.assertEqual(result.risk_score, 3)
        self.assertEqual(result.priority, "Moderate")
        self.assertFalse(result.has_emergency_alert())

    def test_high_priority_by_combined_score_without_emergency(self):
        result = self.analyzer.assess(
            "A003",
            "P001",
            38.9,
            144,
            92,
            108,
            symptoms=["Dizziness or lightheadedness"],
            patient_age=45,
        )
        self.assertGreaterEqual(result.risk_score, 6)
        self.assertEqual(result.priority, "High")
        self.assertFalse(result.has_emergency_alert())

    def test_emergency_symptom_forces_high_and_alert(self):
        result = self.analyzer.assess(
            "A004",
            "P001",
            36.8,
            120,
            78,
            74,
            symptoms=["Chest pain or pressure"],
            patient_age=32,
        )
        self.assertEqual(result.priority, "High")
        self.assertTrue(result.has_emergency_alert())
        self.assertTrue(
            any("Chest pain or pressure" in alert for alert in result.emergency_alerts)
        )

    def test_critical_vital_triggers_emergency(self):
        result = self.analyzer.assess(
            "A005", "P001", 39.8, 120, 78, 88, symptoms=[], patient_age=25
        )
        self.assertEqual(result.priority, "High")
        self.assertTrue(result.has_emergency_alert())

    def test_age_caution_and_custom_symptom(self):
        result = self.analyzer.assess(
            "A006",
            "P001",
            36.7,
            120,
            78,
            72,
            symptoms=["Mild rash"],
            patient_age=70,
        )
        self.assertEqual(result.risk_score, 1)
        self.assertEqual(result.priority, "Low")
        self.assertTrue(any("Age caution" in r for r in result.reasons))
        self.assertTrue(any("Custom symptom" in r for r in result.reasons))

    def test_custom_rules_do_not_mutate_defaults(self):
        custom = RiskAnalyzer(rules={"thresholds": {"moderate_score": 2, "high_score": 4}})
        self.assertEqual(custom.get_configured_rules()["thresholds"]["high_score"], 4)
        self.assertEqual(RiskAnalyzer.DEFAULT_RULES["thresholds"]["high_score"], 6)


class TestPatientManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        base = Path(self.temp_dir.name)
        self.manager = PatientManager(
            patients_path=base / "patients.csv",
            assessments_path=base / "assessments.csv",
        )
        self.analyzer = RiskAnalyzer()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_register_search_update_patient(self):
        p1 = self.manager.register_patient("Ayesha Noor", 29, "Female")
        p2 = self.manager.register_patient("Bilal Hassan", 51, "Male")
        self.assertEqual(p1.patient_id, "P001")
        self.assertEqual(p2.patient_id, "P002")

        with self.assertRaises(ValueError):
            self.manager.register_patient("Duplicate", 40, "Other", patient_id="p001")

        self.assertEqual(len(self.manager.search_patients("ayesha")), 1)
        self.assertEqual(len(self.manager.search_patients("P002")), 1)
        self.assertEqual(len(self.manager.search_patients("")), 2)

        updated = self.manager.update_patient("P001", name="Ayesha Khan", age=30)
        self.assertEqual(updated.name, "Ayesha Khan")
        self.assertEqual(self.manager.get_patient_by_id("p001").age, 30)

        with self.assertRaises(ValueError):
            self.manager.update_patient("P999", name="Missing")

    def test_save_and_retrieve_assessment_history(self):
        patient = self.manager.register_patient("Usman Ali", 40, "Male")

        a1 = self.analyzer.assess(
            "A001",
            patient.patient_id,
            36.8,
            120,
            78,
            72,
            symptoms=[],
            patient_age=patient.age,
            assessment_date="2026-12-01 09:00:00",
        )
        a2 = self.analyzer.assess(
            "A002",
            patient.patient_id,
            38.2,
            135,
            86,
            95,
            symptoms=["Persistent cough"],
            patient_age=patient.age,
            assessment_date="2026-12-05 14:30:00",
        )
        self.manager.save_assessment(a1)
        self.manager.save_assessment(a2)

        with self.assertRaises(ValueError):
            self.manager.save_assessment(a1)

        unregistered = self.analyzer.assess(
            "A003", "P999", 36.8, 120, 80, 72, symptoms=[]
        )
        with self.assertRaises(ValueError):
            self.manager.save_assessment(unregistered)

        history = self.manager.get_patient_history(patient.patient_id)
        self.assertEqual([h.assessment_id for h in history], ["A002", "A001"])

        recent = self.manager.get_recent_assessments(limit=1)
        self.assertEqual(len(recent), 1)
        self.assertEqual(recent[0]["patient_name"], "Usman Ali")

    def test_patient_summaries_filter_and_priority_sort(self):
        p_low = self.manager.register_patient("Zara Low", 24, "Female")
        p_high = self.manager.register_patient("Omar High", 46, "Male")
        p_alert = self.manager.register_patient("Nadia Alert", 33, "Female")
        p_mod = self.manager.register_patient("Hamza Mod", 55, "Male")
        p_none = self.manager.register_patient("Lina New", 19, "Other")

        self.manager.save_assessment(
            self.analyzer.assess(
                "A001", p_low.patient_id, 36.8, 118, 76, 72,
                symptoms=[], patient_age=p_low.age,
                assessment_date="2026-12-01 09:00:00",
            )
        )
        self.manager.save_assessment(
            self.analyzer.assess(
                "A002", p_high.patient_id, 38.9, 144, 92, 108,
                symptoms=["Persistent vomiting or diarrhea"],
                patient_age=p_high.age,
                assessment_date="2026-12-02 09:00:00",
            )
        )
        self.manager.save_assessment(
            self.analyzer.assess(
                "A003", p_alert.patient_id, 36.8, 120, 78, 74,
                symptoms=["Chest pain or pressure"],
                patient_age=p_alert.age,
                assessment_date="2026-12-03 09:00:00",
            )
        )
        self.manager.save_assessment(
            self.analyzer.assess(
                "A004", p_mod.patient_id, 38.0, 120, 78, 80,
                symptoms=["Sore throat"],
                patient_age=p_mod.age,
                assessment_date="2026-12-04 09:00:00",
            )
        )

        # Default order ranks strictly by numeric risk points descending
        # (9, 5, 3, 0, Unassessed).
        default_ranked = self.manager.get_patient_summaries()
        self.assertEqual(
            [row["patient_id"] for row in default_ranked],
            [
                p_high.patient_id,
                p_alert.patient_id,
                p_mod.patient_id,
                p_low.patient_id,
                p_none.patient_id,
            ],
        )

        # Priority queue order places emergency alerts ahead of non alert High,
        # followed by Moderate, Low, and Unassessed.
        ranked = self.manager.get_patient_summaries(sort_by="priority")
        self.assertEqual(
            [row["patient_id"] for row in ranked],
            [
                p_alert.patient_id,
                p_high.patient_id,
                p_mod.patient_id,
                p_low.patient_id,
                p_none.patient_id,
            ],
        )
        self.assertEqual(ranked[0]["latest_priority"], "High")
        self.assertTrue(ranked[0]["has_emergency_alert"])
        self.assertEqual(ranked[-1]["latest_priority"], "Unassessed")
        self.assertEqual(ranked[-1]["emergency_alert"], "-")

        only_alerts = self.manager.get_patient_summaries(emergency_only=True)
        self.assertEqual([r["patient_id"] for r in only_alerts], [p_alert.patient_id])

        filtered = self.manager.get_patient_summaries(
            priorities=["Moderate", "Unassessed"],
            genders=["Male", "Other"],
            age_range=(18, 60),
        )
        self.assertEqual(
            [r["patient_id"] for r in filtered],
            [p_mod.patient_id, p_none.patient_id],
        )

        empty = self.manager.get_patient_summaries(priorities=[])
        self.assertEqual(empty, [])

        by_newest = self.manager.get_patient_summaries(sort_by="newest_assessment")
        self.assertEqual(by_newest[0]["patient_id"], p_mod.patient_id)
        self.assertEqual(by_newest[-1]["patient_id"], p_none.patient_id)

        by_age = self.manager.get_patient_summaries(sort_by="age_asc")
        self.assertEqual(by_age[0]["patient_id"], p_none.patient_id)
        self.assertEqual(by_age[-1]["patient_id"], p_mod.patient_id)

        self.assertEqual(self.manager.get_score_bounds(), (0, 9))

        by_score_desc = self.manager.get_patient_summaries(sort_by="score_desc")
        self.assertEqual(
            [r["patient_id"] for r in by_score_desc],
            [
                p_high.patient_id,
                p_alert.patient_id,
                p_mod.patient_id,
                p_low.patient_id,
                p_none.patient_id,
            ],
        )

        by_score_asc = self.manager.get_patient_summaries(sort_by="score_asc")
        self.assertEqual(
            [r["patient_id"] for r in by_score_asc],
            [
                p_low.patient_id,
                p_mod.patient_id,
                p_alert.patient_id,
                p_high.patient_id,
                p_none.patient_id,
            ],
        )

        points_filtered = self.manager.get_patient_summaries(
            score_range=(3, 5),
            sort_by="score_desc",
        )
        self.assertEqual(
            [r["patient_id"] for r in points_filtered],
            [p_alert.patient_id, p_mod.patient_id],
        )

        with self.assertRaises(ValueError):
            self.manager.get_patient_summaries(sort_by="invalid_sort")


@unittest.skipUnless(
    HAS_ANALYTICS_LIBS,
    "pandas, numpy, matplotlib, and seaborn are not installed yet",
)
class TestDataAnalysis(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        base = Path(self.temp_dir.name)
        self.patients_path = base / "patients.csv"
        self.assessments_path = base / "assessments.csv"
        self.manager = PatientManager(self.patients_path, self.assessments_path)
        self.analyzer = RiskAnalyzer()
        self.analytics = DataAnalysis(self.patients_path, self.assessments_path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_empty_dataset_handling(self):
        metrics = self.analytics.get_summary_metrics()
        self.assertEqual(metrics["total_patients"], 0)
        self.assertEqual(metrics["total_assessments"], 0)
        self.assertIsNone(metrics["average_age"])
        fig = self.analytics.create_priority_chart()
        plt.close(fig)

    def test_metrics_filters_and_charts(self):
        p1 = self.manager.register_patient("Fictional One", 20, "Female")
        p2 = self.manager.register_patient("Fictional Two", 60, "Male")
        self.manager.save_assessment(
            self.analyzer.assess("A001", p1.patient_id, 36.8, 118, 76, 70, [], p1.age)
        )
        self.manager.save_assessment(
            self.analyzer.assess(
                "A002",
                p2.patient_id,
                38.4,
                142,
                92,
                104,
                ["Severe headache", "Dizziness or lightheadedness"],
                p2.age,
            )
        )

        metrics = self.analytics.get_summary_metrics()
        self.assertEqual(metrics["total_patients"], 2)
        self.assertEqual(metrics["total_assessments"], 2)
        self.assertAlmostEqual(metrics["average_age"], 40.0)
        self.assertAlmostEqual(metrics["average_temperature"], 37.6)

        filtered = self.analytics.filter_records(priorities=["High"], genders=["Male"])
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered.iloc[0]["assessment_id"], "A002")

        by_points = self.analytics.filter_records(score_range=(1, 20))
        self.assertEqual(len(by_points), 1)
        self.assertEqual(by_points.iloc[0]["assessment_id"], "A002")

        empty_priorities = self.analytics.filter_records(priorities=[])
        self.assertEqual(len(empty_priorities), 0)

        for fig in (
            self.analytics.create_priority_chart(),
            self.analytics.create_age_distribution_chart(),
            self.analytics.create_vitals_scatter_chart(),
            self.analytics.create_symptom_frequency_chart(),
            self.analytics.create_blood_pressure_chart(),
        ):
            plt.close(fig)


if __name__ == "__main__":
    unittest.main()
