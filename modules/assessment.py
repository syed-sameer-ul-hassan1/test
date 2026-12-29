from datetime import datetime


class Assessment:
    VALID_PRIORITIES = ("Low", "Moderate", "High")
    LIST_SEPARATOR = "; "

    def __init__(
        self,
        assessment_id,
        patient_id,
        temperature_c,
        systolic_bp,
        diastolic_bp,
        heart_rate,
        symptoms=None,
        risk_score=0,
        priority="Low",
        reasons=None,
        emergency_alerts=None,
        assessment_date=None,
    ):
        self.assessment_id = self._validate_text(assessment_id, "Assessment ID")
        self.patient_id = self._validate_text(patient_id, "Patient ID")
        self.temperature_c = self._validate_temperature(temperature_c)
        self.systolic_bp = self._validate_int_range(
            systolic_bp, "Systolic blood pressure", 50, 300
        )
        self.diastolic_bp = self._validate_int_range(
            diastolic_bp, "Diastolic blood pressure", 30, 200
        )
        if self.diastolic_bp >= self.systolic_bp:
            raise ValueError(
                "Diastolic blood pressure must be lower than systolic blood pressure."
            )
        self.heart_rate = self._validate_int_range(
            heart_rate, "Heart rate", 20, 250
        )
        self.symptoms = self._normalize_list(symptoms)
        self.risk_score = self._validate_non_negative_int(risk_score, "Risk score")
        self.priority = self._validate_priority(priority)
        self.reasons = self._normalize_list(reasons)
        self.emergency_alerts = self._normalize_list(emergency_alerts)

        if assessment_date is None or str(assessment_date).strip() == "":
            self.assessment_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            self.assessment_date = self._validate_text(
                assessment_date, "Assessment date"
            )

    def _validate_text(self, value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty text value.")
        return value.strip()

    def _validate_temperature(self, value):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Body temperature must be a number in Celsius.")
        temp = round(float(value), 1)
        if temp < 30.0 or temp > 45.0:
            raise ValueError("Body temperature must be between 30.0 and 45.0 C.")
        return temp

    def _validate_int_range(self, value, field_name, minimum, maximum):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{field_name} must be a whole number.")
        if value < minimum or value > maximum:
            raise ValueError(
                f"{field_name} must be between {minimum} and {maximum}."
            )
        return value

    def _validate_non_negative_int(self, value, field_name):
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError(f"{field_name} must be a whole number.")
        if value < 0:
            raise ValueError(f"{field_name} cannot be negative.")
        return value

    def _validate_priority(self, value):
        cleaned = self._validate_text(value, "Priority")
        priority_map = {item.lower(): item for item in self.VALID_PRIORITIES}
        if cleaned.lower() not in priority_map:
            allowed = ", ".join(self.VALID_PRIORITIES)
            raise ValueError(f"Priority must be one of: {allowed}.")
        return priority_map[cleaned.lower()]

    def _normalize_list(self, items):
        if items is None:
            return []
        if isinstance(items, str):
            raw_items = items.split(self.LIST_SEPARATOR)
        elif isinstance(items, (list, tuple)):
            raw_items = items
        else:
            raise ValueError("List field must be a list, tuple, or text value.")

        cleaned = []
        seen = set()
        for item in raw_items:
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

    def has_emergency_alert(self):
        return len(self.emergency_alerts) > 0

    def get_details(self):
        return {
            "assessment_id": self.assessment_id,
            "patient_id": self.patient_id,
            "temperature_c": self.temperature_c,
            "systolic_bp": self.systolic_bp,
            "diastolic_bp": self.diastolic_bp,
            "heart_rate": self.heart_rate,
            "symptoms": list(self.symptoms),
            "risk_score": self.risk_score,
            "priority": self.priority,
            "reasons": list(self.reasons),
            "emergency_alerts": list(self.emergency_alerts),
            "assessment_date": self.assessment_date,
        }

    def to_csv_dict(self):
        return {
            "assessment_id": self.assessment_id,
            "patient_id": self.patient_id,
            "temperature_c": f"{self.temperature_c:.1f}",
            "systolic_bp": str(self.systolic_bp),
            "diastolic_bp": str(self.diastolic_bp),
            "heart_rate": str(self.heart_rate),
            "symptoms": self.LIST_SEPARATOR.join(self.symptoms),
            "risk_score": str(self.risk_score),
            "priority": self.priority,
            "reasons": self.LIST_SEPARATOR.join(self.reasons),
            "emergency_alerts": self.LIST_SEPARATOR.join(self.emergency_alerts),
            "assessment_date": self.assessment_date,
        }

    def get_summary(self):
        alert_text = "Yes" if self.has_emergency_alert() else "No"
        return (
            f"{self.assessment_id} | Patient: {self.patient_id} | "
            f"Priority: {self.priority} | Score: {self.risk_score} | "
            f"Emergency Alert: {alert_text}"
        )

    @classmethod
    def _parse_int(cls, value, field_name):
        if isinstance(value, bool):
            raise ValueError(f"{field_name} must be a whole number.")
        if isinstance(value, int):
            return value
        if isinstance(value, str) and value.strip().lstrip("-").isdigit():
            return int(value.strip())
        raise ValueError(f"{field_name} must be a whole number.")

    @classmethod
    def _parse_float(cls, value, field_name):
        if isinstance(value, bool):
            raise ValueError(f"{field_name} must be a number.")
        try:
            return float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{field_name} must be a number.") from exc

    @classmethod
    def from_dict(cls, data):
        required_keys = (
            "assessment_id",
            "patient_id",
            "temperature_c",
            "systolic_bp",
            "diastolic_bp",
            "heart_rate",
            "risk_score",
            "priority",
        )
        missing = [key for key in required_keys if key not in data]
        if missing:
            raise ValueError(f"Missing assessment fields: {', '.join(missing)}.")

        return cls(
            assessment_id=data["assessment_id"],
            patient_id=data["patient_id"],
            temperature_c=cls._parse_float(data["temperature_c"], "Body temperature"),
            systolic_bp=cls._parse_int(data["systolic_bp"], "Systolic blood pressure"),
            diastolic_bp=cls._parse_int(data["diastolic_bp"], "Diastolic blood pressure"),
            heart_rate=cls._parse_int(data["heart_rate"], "Heart rate"),
            symptoms=data.get("symptoms", ""),
            risk_score=cls._parse_int(data["risk_score"], "Risk score"),
            priority=data["priority"],
            reasons=data.get("reasons", ""),
            emergency_alerts=data.get("emergency_alerts", ""),
            assessment_date=data.get("assessment_date"),
        )

    def __str__(self):
        return self.get_summary()
