import copy

from modules.assessment import Assessment


class RiskAnalyzer:
    RULE_NOTICE = (
        "All thresholds, weights, and warning symptoms in this class are "
        "educational demonstration rules only. They are not medically validated "
        "clinical thresholds and do not produce medical diagnoses."
    )

    DEFAULT_RULES = {
        "thresholds": {
            "moderate_score": 3,
            "high_score": 6,
        },
        "temperature_c": {
            "very_low_max": 35.0,
            "mild_low_max": 36.0,
            "normal_max": 37.5,
            "mild_high_max": 38.5,
            "high_max": 39.5,
        },
        "blood_pressure": {
            "low_systolic": 90,
            "low_diastolic": 60,
            "borderline_systolic": 130,
            "borderline_diastolic": 85,
            "high_systolic": 140,
            "high_diastolic": 90,
            "very_high_systolic": 180,
            "very_high_diastolic": 120,
        },
        "heart_rate": {
            "critical_low": 45,
            "very_low": 50,
            "mild_low": 60,
            "normal_max": 100,
            "elevated_max": 120,
            "critical_high": 130,
        },
        "age_caution": {
            "young_threshold": 5,
            "older_threshold": 65,
            "score": 1,
        },
        "emergency_symptoms": {
            "Chest pain or pressure": 5,
            "Difficulty breathing or shortness of breath": 5,
            "Confusion or sudden disorientation": 5,
            "Fainting or loss of consciousness": 5,
            "Severe bleeding": 5,
            "Sudden weakness or numbness on one side": 5,
            "Bluish lips or face": 5,
        },
        "standard_symptoms": {
            "Persistent vomiting or diarrhea": 2,
            "Dizziness or lightheadedness": 2,
            "Severe headache": 2,
            "High fever with chills": 2,
            "Persistent cough": 1,
            "Sore throat": 1,
            "Fatigue or weakness": 1,
            "Mild body aches": 1,
            "Nausea": 1,
            "Runny nose": 1,
        },
    }

    def __init__(self, rules=None):
        if rules is None:
            self.rules = copy.deepcopy(self.DEFAULT_RULES)
        else:
            self.rules = self._merge_rules(copy.deepcopy(self.DEFAULT_RULES), rules)

    def _merge_rules(self, base, overrides):
        for key, value in overrides.items():
            if isinstance(value, dict) and isinstance(base.get(key), dict):
                base[key] = self._merge_rules(base[key], value)
            else:
                base[key] = value
        return base

    def get_configured_rules(self):
        return copy.deepcopy(self.rules)

    def get_all_symptoms(self):
        return {
            "emergency": list(self.rules["emergency_symptoms"].keys()),
            "standard": list(self.rules["standard_symptoms"].keys()),
        }

    def validate_vitals(self, temperature_c, systolic_bp, diastolic_bp, heart_rate):
        if isinstance(temperature_c, bool) or not isinstance(temperature_c, (int, float)):
            raise ValueError("Body temperature must be a number in Celsius.")
        temp = round(float(temperature_c), 1)
        if temp < 30.0 or temp > 45.0:
            raise ValueError("Body temperature must be between 30.0 and 45.0 C.")

        if isinstance(systolic_bp, bool) or not isinstance(systolic_bp, int):
            raise ValueError("Systolic blood pressure must be a whole number.")
        if systolic_bp < 50 or systolic_bp > 300:
            raise ValueError("Systolic blood pressure must be between 50 and 300 mmHg.")

        if isinstance(diastolic_bp, bool) or not isinstance(diastolic_bp, int):
            raise ValueError("Diastolic blood pressure must be a whole number.")
        if diastolic_bp < 30 or diastolic_bp > 200:
            raise ValueError("Diastolic blood pressure must be between 30 and 200 mmHg.")

        if diastolic_bp >= systolic_bp:
            raise ValueError(
                "Diastolic blood pressure must be lower than systolic blood pressure."
            )

        if isinstance(heart_rate, bool) or not isinstance(heart_rate, int):
            raise ValueError("Heart rate must be a whole number.")
        if heart_rate < 20 or heart_rate > 250:
            raise ValueError("Heart rate must be between 20 and 250 bpm.")

        return temp, systolic_bp, diastolic_bp, heart_rate

    def _clean_symptoms(self, symptoms):
        if symptoms is None:
            return []
        if isinstance(symptoms, str):
            raw_list = [item.strip() for item in symptoms.split(",")]
        elif isinstance(symptoms, (list, tuple)):
            raw_list = symptoms
        else:
            raise ValueError("Symptoms must be a list of symptom names.")

        cleaned = []
        seen = set()
        for item in raw_list:
            if not isinstance(item, str):
                continue
            text = item.strip()
            if not text:
                continue
            key = text.lower()
            if key not in seen:
                seen.add(key)
                cleaned.append(text)
        return cleaned

    def _evaluate_temperature(self, temp):
        limits = self.rules["temperature_c"]
        if temp < limits["very_low_max"]:
            return (
                3,
                [f"Body temperature {temp:.1f} C is below {limits['very_low_max']:.1f} C (+3 demonstration points)."],
                [f"Very low body temperature entered ({temp:.1f} C). Seek urgent professional medical evaluation."],
            )
        if temp < limits["mild_low_max"]:
            return (
                1,
                [f"Body temperature {temp:.1f} C is slightly below baseline {limits['mild_low_max']:.1f} C (+1 demonstration point)."],
                [],
            )
        if temp <= limits["normal_max"]:
            return 0, [], []
        if temp <= limits["mild_high_max"]:
            return (
                2,
                [f"Body temperature {temp:.1f} C is mildly elevated above {limits['normal_max']:.1f} C (+2 demonstration points)."],
                [],
            )
        if temp <= limits["high_max"]:
            return (
                3,
                [f"Body temperature {temp:.1f} C is elevated above {limits['mild_high_max']:.1f} C (+3 demonstration points)."],
                [],
            )
        return (
            4,
            [f"Body temperature {temp:.1f} C is above {limits['high_max']:.1f} C (+4 demonstration points)."],
            [f"Very high body temperature entered ({temp:.1f} C). Seek urgent professional medical evaluation."],
        )

    def _evaluate_blood_pressure(self, systolic, diastolic):
        bp = self.rules["blood_pressure"]
        if systolic >= bp["very_high_systolic"] or diastolic >= bp["very_high_diastolic"]:
            return (
                4,
                [f"Blood pressure {systolic}/{diastolic} mmHg exceeds demonstration high alert limit (+4 points)."],
                [f"Very high blood pressure reading entered ({systolic}/{diastolic} mmHg). Seek immediate emergency assessment."],
            )
        if systolic < bp["low_systolic"] or diastolic < bp["low_diastolic"]:
            alerts = []
            if systolic < bp["low_systolic"]:
                alerts.append(
                    f"Very low systolic blood pressure entered ({systolic}/{diastolic} mmHg). Seek immediate emergency assessment."
                )
            return (
                3,
                [f"Blood pressure {systolic}/{diastolic} mmHg is below demonstration baseline (+3 points)."],
                alerts,
            )
        if systolic >= bp["high_systolic"] or diastolic >= bp["high_diastolic"]:
            return (
                2,
                [f"Blood pressure {systolic}/{diastolic} mmHg is above demonstration threshold {bp['high_systolic']}/{bp['high_diastolic']} (+2 points)."],
                [],
            )
        if systolic >= bp["borderline_systolic"] or diastolic >= bp["borderline_diastolic"]:
            return (
                1,
                [f"Blood pressure {systolic}/{diastolic} mmHg is borderline elevated (+1 point)."],
                [],
            )
        return 0, [], []

    def _evaluate_heart_rate(self, heart_rate):
        hr = self.rules["heart_rate"]
        if heart_rate < hr["very_low"]:
            alerts = []
            if heart_rate < hr["critical_low"]:
                alerts.append(
                    f"Very low heart rate entered ({heart_rate} bpm). Seek immediate emergency assessment."
                )
            return (
                3,
                [f"Heart rate {heart_rate} bpm is below {hr['very_low']} bpm (+3 demonstration points)."],
                alerts,
            )
        if heart_rate < hr["mild_low"]:
            return (
                1,
                [f"Heart rate {heart_rate} bpm is slightly below {hr['mild_low']} bpm (+1 demonstration point)."],
                [],
            )
        if heart_rate <= hr["normal_max"]:
            return 0, [], []
        if heart_rate <= hr["elevated_max"]:
            return (
                2,
                [f"Heart rate {heart_rate} bpm is elevated above {hr['normal_max']} bpm (+2 demonstration points)."],
                [],
            )
        alerts = []
        if heart_rate > hr["critical_high"]:
            alerts.append(
                f"Very high heart rate entered ({heart_rate} bpm). Seek immediate emergency assessment."
            )
        return (
            4,
            [f"Heart rate {heart_rate} bpm is above {hr['elevated_max']} bpm (+4 demonstration points)."],
            alerts,
        )

    def _evaluate_symptoms(self, symptoms):
        emergency_lookup = {
            name.lower(): (name, weight)
            for name, weight in self.rules["emergency_symptoms"].items()
        }
        standard_lookup = {
            name.lower(): (name, weight)
            for name, weight in self.rules["standard_symptoms"].items()
        }

        score = 0
        reasons = []
        alerts = []
        normalized_symptoms = []

        for symptom in symptoms:
            key = symptom.lower()
            if key in emergency_lookup:
                label, weight = emergency_lookup[key]
                score += weight
                reasons.append(f"Warning symptom flagged: {label} (+{weight} demonstration points).")
                alerts.append(
                    f"Warning symptom detected ({label}). Seek immediate professional emergency assistance."
                )
                normalized_symptoms.append(label)
            elif key in standard_lookup:
                label, weight = standard_lookup[key]
                score += weight
                reasons.append(f"Reported symptom: {label} (+{weight} demonstration point{'s' if weight != 1 else ''}).")
                normalized_symptoms.append(label)
            else:
                reasons.append(
                    f"Custom symptom noted for manual review (not scored by demonstration rules): {symptom}."
                )
                normalized_symptoms.append(symptom)

        return score, reasons, alerts, normalized_symptoms

    def _determine_priority(self, score, emergency_alerts):
        if emergency_alerts:
            return "High"
        thresholds = self.rules["thresholds"]
        if score >= thresholds["high_score"]:
            return "High"
        if score >= thresholds["moderate_score"]:
            return "Moderate"
        return "Low"

    def assess(
        self,
        assessment_id,
        patient_id,
        temperature_c,
        systolic_bp,
        diastolic_bp,
        heart_rate,
        symptoms=None,
        patient_age=None,
        assessment_date=None,
    ):
        temp, systolic, diastolic, hr = self.validate_vitals(
            temperature_c, systolic_bp, diastolic_bp, heart_rate
        )
        cleaned_symptoms = self._clean_symptoms(symptoms)

        total_score = 0
        reasons = []
        emergency_alerts = []

        for step_score, step_reasons, step_alerts in (
            self._evaluate_temperature(temp),
            self._evaluate_blood_pressure(systolic, diastolic),
            self._evaluate_heart_rate(hr),
        ):
            total_score += step_score
            reasons.extend(step_reasons)
            emergency_alerts.extend(step_alerts)

        sym_score, sym_reasons, sym_alerts, normalized_symptoms = self._evaluate_symptoms(
            cleaned_symptoms
        )
        total_score += sym_score
        reasons.extend(sym_reasons)
        emergency_alerts.extend(sym_alerts)

        if patient_age is not None:
            if isinstance(patient_age, bool) or not isinstance(patient_age, int):
                raise ValueError("Patient age must be a whole number.")
            if patient_age < 0 or patient_age > 120:
                raise ValueError("Patient age must be between 0 and 120.")
            age_rule = self.rules["age_caution"]
            if (
                patient_age < age_rule["young_threshold"]
                or patient_age >= age_rule["older_threshold"]
            ):
                total_score += age_rule["score"]
                reasons.append(
                    f"Age caution factor applied for age {patient_age} (+{age_rule['score']} demonstration point)."
                )

        if not reasons:
            reasons.append(
                "Entered vital signs fell within configured demonstration baselines and no configured symptoms were selected."
            )

        priority = self._determine_priority(total_score, emergency_alerts)

        return Assessment(
            assessment_id=assessment_id,
            patient_id=patient_id,
            temperature_c=temp,
            systolic_bp=systolic,
            diastolic_bp=diastolic,
            heart_rate=hr,
            symptoms=normalized_symptoms,
            risk_score=total_score,
            priority=priority,
            reasons=reasons,
            emergency_alerts=emergency_alerts,
            assessment_date=assessment_date,
        )

    @staticmethod
    def get_priority_guidance(priority, has_emergency=False):
        if has_emergency:
            return (
                "Emergency warning indicator triggered by demonstration rules. "
                "Do not rely on this prototype. Contact local emergency services "
                "or seek immediate professional medical care without delay."
            )
        if priority == "High":
            return (
                "High demonstration priority based on combined configured rules. "
                "This is not a medical diagnosis. Contact a qualified healthcare "
                "professional promptly and seek emergency care if symptoms are severe."
            )
        if priority == "Moderate":
            return (
                "Moderate demonstration priority based on configured rules. "
                "This is not a medical diagnosis. Consult a qualified healthcare "
                "professional for proper evaluation, and seek urgent care if anything worsens."
            )
        return (
            "Low demonstration priority based on configured rules. A Low result "
            "does not mean the person is medically safe. If symptoms persist, worsen, "
            "or cause concern, consult a qualified healthcare professional."
        )
