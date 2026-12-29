from datetime import datetime


class Patient:
    VALID_GENDERS = ("Female", "Male", "Other", "Prefer not to say")

    def __init__(self, patient_id, name, age, gender, created_at=None):
        self.patient_id = self._validate_text(patient_id, "Patient ID")
        self.name = self._validate_text(name, "Patient name")
        self.age = self._validate_age(age)
        self.gender = self._validate_gender(gender)

        if created_at is None:
            self.created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        else:
            self.created_at = self._validate_text(created_at, "Created date")

    def _validate_text(self, value, field_name):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty text value.")
        return value.strip()

    def _validate_age(self, age):
        if isinstance(age, bool) or not isinstance(age, int):
            raise ValueError("Age must be a whole number.")
        if age < 0 or age > 120:
            raise ValueError("Age must be between 0 and 120.")
        return age

    def _validate_gender(self, gender):
        cleaned = self._validate_text(gender, "Gender")
        gender_map = {item.lower(): item for item in self.VALID_GENDERS}
        if cleaned.lower() not in gender_map:
            allowed = ", ".join(self.VALID_GENDERS)
            raise ValueError(f"Gender must be one of: {allowed}.")
        return gender_map[cleaned.lower()]

    def update_details(self, name=None, age=None, gender=None):
        new_name = (
            self.name if name is None else self._validate_text(name, "Patient name")
        )
        new_age = self.age if age is None else self._validate_age(age)
        new_gender = (
            self.gender if gender is None else self._validate_gender(gender)
        )

        self.name = new_name
        self.age = new_age
        self.gender = new_gender

    def get_details(self):
        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "age": self.age,
            "gender": self.gender,
            "created_at": self.created_at,
        }

    def get_summary(self):
        return (
            f"{self.patient_id} | {self.name} | "
            f"Age: {self.age} | {self.gender}"
        )

    @classmethod
    def from_dict(cls, data):
        required_keys = ("patient_id", "name", "age", "gender")
        missing = [key for key in required_keys if key not in data]
        if missing:
            raise ValueError(f"Missing patient fields: {', '.join(missing)}.")

        raw_age = data["age"]
        if isinstance(raw_age, str) and raw_age.strip().isdigit():
            parsed_age = int(raw_age.strip())
        else:
            parsed_age = raw_age

        return cls(
            patient_id=data["patient_id"],
            name=data["name"],
            age=parsed_age,
            gender=data["gender"],
            created_at=data.get("created_at"),
        )

    def __str__(self):
        return self.get_summary()
