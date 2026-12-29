import csv
from pathlib import Path

from modules.assessment import Assessment
from modules.patient import Patient


class PatientManager:
    PATIENT_COLUMNS = [
        "patient_id",
        "name",
        "age",
        "gender",
        "created_at",
    ]

    ASSESSMENT_COLUMNS = [
        "assessment_id",
        "patient_id",
        "temperature_c",
        "systolic_bp",
        "diastolic_bp",
        "heart_rate",
        "symptoms",
        "risk_score",
        "priority",
        "reasons",
        "emergency_alerts",
        "assessment_date",
    ]

    PRIORITY_ORDER = ("High", "Moderate", "Low", "Unassessed")
    PRIORITY_RANK = {
        "High": 3,
        "Moderate": 2,
        "Low": 1,
        "Unassessed": 0,
    }
    SORT_OPTIONS = (
        "score_desc",
        "score_asc",
        "priority",
        "newest_assessment",
        "patient_id",
        "name",
        "age_desc",
        "age_asc",
    )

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
        self.ensure_files()

    def ensure_files(self):
        self._ensure_csv(self.patients_path, self.PATIENT_COLUMNS)
        self._ensure_csv(self.assessments_path, self.ASSESSMENT_COLUMNS)

    def _ensure_csv(self, file_path, columns):
        file_path.parent.mkdir(parents=True, exist_ok=True)
        if not file_path.exists() or file_path.stat().st_size == 0:
            with open(file_path, "w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=columns)
                writer.writeheader()

    def _generate_next_id(self, existing_ids, prefix):
        max_num = 0
        for item_id in existing_ids:
            if not item_id.upper().startswith(prefix):
                continue
            suffix = item_id[len(prefix):]
            if suffix.isdigit():
                max_num = max(max_num, int(suffix))
        return f"{prefix}{max_num + 1:03d}"

    def generate_patient_id(self):
        patients = self.load_patients()
        return self._generate_next_id([p.patient_id for p in patients], "P")

    def generate_assessment_id(self):
        assessments = self.load_assessments()
        return self._generate_next_id([a.assessment_id for a in assessments], "A")

    def load_patients(self):
        self.ensure_files()
        patients = []
        with open(self.patients_path, "r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if not row or not any(str(v).strip() for v in row.values() if v is not None):
                    continue
                patients.append(Patient.from_dict(row))
        return patients

    def save_patients(self, patients):
        self.patients_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.patients_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=self.PATIENT_COLUMNS)
            writer.writeheader()
            for patient in patients:
                writer.writerow(patient.get_details())

    def register_patient(self, name, age, gender, patient_id=None):
        patients = self.load_patients()
        new_id = (
            self._generate_next_id([p.patient_id for p in patients], "P")
            if patient_id is None
            else patient_id
        )
        new_patient = Patient(
            patient_id=new_id,
            name=name,
            age=age,
            gender=gender,
        )

        existing_ids = {p.patient_id.lower() for p in patients}
        if new_patient.patient_id.lower() in existing_ids:
            raise ValueError(f"Patient ID '{new_patient.patient_id}' already exists.")

        patients.append(new_patient)
        self.save_patients(patients)
        return new_patient

    def get_patient_by_id(self, patient_id):
        if not isinstance(patient_id, str) or not patient_id.strip():
            return None
        target = patient_id.strip().lower()
        for patient in self.load_patients():
            if patient.patient_id.lower() == target:
                return patient
        return None

    def search_patients(self, query=""):
        patients = self.load_patients()
        if query is None or not str(query).strip():
            return patients
        term = str(query).strip().lower()
        return [
            patient
            for patient in patients
            if term in patient.patient_id.lower() or term in patient.name.lower()
        ]

    def update_patient(self, patient_id, name=None, age=None, gender=None):
        if not isinstance(patient_id, str) or not patient_id.strip():
            raise ValueError("Patient ID must be provided.")
        target = patient_id.strip().lower()
        patients = self.load_patients()

        for patient in patients:
            if patient.patient_id.lower() == target:
                patient.update_details(name=name, age=age, gender=gender)
                self.save_patients(patients)
                return patient

        raise ValueError(f"Patient ID '{patient_id.strip()}' was not found.")

    def load_assessments(self):
        self.ensure_files()
        assessments = []
        with open(self.assessments_path, "r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if not row or not any(str(v).strip() for v in row.values() if v is not None):
                    continue
                assessments.append(Assessment.from_dict(row))
        return assessments

    def save_assessments(self, assessments):
        self.assessments_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.assessments_path, "w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=self.ASSESSMENT_COLUMNS)
            writer.writeheader()
            for assessment in assessments:
                writer.writerow(assessment.to_csv_dict())

    def save_assessment(self, assessment):
        if not isinstance(assessment, Assessment):
            raise TypeError("Expected an Assessment object.")

        if self.get_patient_by_id(assessment.patient_id) is None:
            raise ValueError(
                f"Patient ID '{assessment.patient_id}' is not registered."
            )

        assessments = self.load_assessments()
        existing_ids = {item.assessment_id.lower() for item in assessments}
        if assessment.assessment_id.lower() in existing_ids:
            raise ValueError(
                f"Assessment ID '{assessment.assessment_id}' already exists."
            )

        assessments.append(assessment)
        self.save_assessments(assessments)
        return assessment

    def get_patient_history(self, patient_id):
        if not isinstance(patient_id, str) or not patient_id.strip():
            return []
        target = patient_id.strip().lower()
        history = [
            item
            for item in self.load_assessments()
            if item.patient_id.lower() == target
        ]
        history.sort(
            key=lambda item: (item.assessment_date, item.assessment_id),
            reverse=True,
        )
        return history

    def get_recent_assessments(self, limit=10):
        patients_map = {
            patient.patient_id.lower(): patient
            for patient in self.load_patients()
        }
        assessments = self.load_assessments()
        assessments.sort(
            key=lambda item: (item.assessment_date, item.assessment_id),
            reverse=True,
        )

        recent = []
        for item in assessments[:limit]:
            patient = patients_map.get(item.patient_id.lower())
            recent.append(
                {
                    "assessment_id": item.assessment_id,
                    "patient_id": item.patient_id,
                    "patient_name": patient.name if patient else "Unknown",
                    "age": patient.age if patient else None,
                    "gender": patient.gender if patient else "Unknown",
                    "temperature_c": item.temperature_c,
                    "blood_pressure": f"{item.systolic_bp}/{item.diastolic_bp}",
                    "heart_rate": item.heart_rate,
                    "risk_score": item.risk_score,
                    "priority": item.priority,
                    "emergency_alert": "Yes" if item.has_emergency_alert() else "No",
                    "assessment_date": item.assessment_date,
                }
            )
        return recent

    def get_score_bounds(self):
        scores = [item.risk_score for item in self.load_assessments()]
        if not scores:
            return None
        return min(scores), max(scores)

    def get_patient_summaries(
        self,
        query="",
        priorities=None,
        genders=None,
        age_range=None,
        score_range=None,
        emergency_only=False,
        sort_by="score_desc",
    ):
        if sort_by not in self.SORT_OPTIONS:
            allowed = ", ".join(self.SORT_OPTIONS)
            raise ValueError(f"Sort option must be one of: {allowed}.")

        term = "" if query is None else str(query).strip().lower()
        priority_filter = None if priorities is None else set(priorities)
        gender_filter = None if genders is None else set(genders)

        latest_by_patient = {}
        counts_by_patient = {}
        for item in self.load_assessments():
            pid = item.patient_id.lower()
            counts_by_patient[pid] = counts_by_patient.get(pid, 0) + 1
            current = latest_by_patient.get(pid)
            if current is None or (item.assessment_date, item.assessment_id) > (
                current.assessment_date,
                current.assessment_id,
            ):
                latest_by_patient[pid] = item

        summaries = []
        for patient in self.load_patients():
            if term and (
                term not in patient.patient_id.lower()
                and term not in patient.name.lower()
            ):
                continue

            if gender_filter is not None and patient.gender not in gender_filter:
                continue

            if age_range is not None and len(age_range) == 2:
                low_age, high_age = age_range
                if not (low_age <= patient.age <= high_age):
                    continue

            pid = patient.patient_id.lower()
            latest = latest_by_patient.get(pid)
            latest_priority = latest.priority if latest else "Unassessed"
            has_alert = latest.has_emergency_alert() if latest else False

            if priority_filter is not None and latest_priority not in priority_filter:
                continue

            if score_range is not None and len(score_range) == 2:
                low_score, high_score = score_range
                if latest is None or not (low_score <= latest.risk_score <= high_score):
                    continue

            if emergency_only and not has_alert:
                continue

            summaries.append(
                {
                    "patient_id": patient.patient_id,
                    "name": patient.name,
                    "age": patient.age,
                    "gender": patient.gender,
                    "created_at": patient.created_at,
                    "assessment_count": counts_by_patient.get(pid, 0),
                    "latest_assessment_id": latest.assessment_id if latest else None,
                    "latest_date": latest.assessment_date if latest else None,
                    "latest_score": latest.risk_score if latest else None,
                    "latest_priority": latest_priority,
                    "priority_rank": self.PRIORITY_RANK[latest_priority],
                    "has_emergency_alert": has_alert,
                    "emergency_alert": ("Yes" if has_alert else "No") if latest else "-",
                }
            )

        # Pre-sort by patient_id so Timsort provides deterministic tie breaking.
        summaries.sort(key=lambda row: row["patient_id"].lower())

        if sort_by == "priority":
            summaries.sort(
                key=lambda row: (
                    row["has_emergency_alert"],
                    row["priority_rank"],
                    row["latest_score"] if row["latest_score"] is not None else -1,
                    row["latest_date"] or "",
                    row["latest_assessment_id"] or "",
                ),
                reverse=True,
            )
        elif sort_by == "score_desc":
            summaries.sort(
                key=lambda row: (
                    row["latest_score"] is not None,
                    row["latest_score"] if row["latest_score"] is not None else -1,
                    row["has_emergency_alert"],
                    row["latest_date"] or "",
                    row["latest_assessment_id"] or "",
                ),
                reverse=True,
            )
        elif sort_by == "score_asc":
            summaries.sort(
                key=lambda row: (
                    row["latest_score"] is None,
                    row["latest_score"] if row["latest_score"] is not None else 0,
                    row["priority_rank"],
                )
            )
        elif sort_by == "newest_assessment":
            summaries.sort(
                key=lambda row: (
                    row["latest_date"] is not None,
                    row["latest_date"] or "",
                    row["latest_assessment_id"] or "",
                ),
                reverse=True,
            )
        elif sort_by == "name":
            summaries.sort(key=lambda row: row["name"].lower())
        elif sort_by == "age_asc":
            summaries.sort(key=lambda row: row["age"])
        elif sort_by == "age_desc":
            summaries.sort(key=lambda row: row["age"], reverse=True)

        return summaries
