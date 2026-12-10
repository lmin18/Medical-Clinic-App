# Developer A: 

import re
from datetime import date


# PART 1: PERSON BASE CLASS
# Parent class for Patient, Doctor, and Nurse.

class Person:

    def __init__(self, person_id, name, phone, email):
        self.person_id = self._required_text(person_id, "Person ID")
        self.name = self._required_text(name, "Name")
        self.phone = self._valid_phone(phone)
        self.email = self._valid_email(email)

    # Static methods for validation of text, phone, and email fields.
    @staticmethod
    def _required_text(value, label):
        # Check that the information is not empty.
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label} cannot be empty.")
        return value.strip()

    @staticmethod
    def _valid_phone(phone):
        # Allow digits and common phone number symbols.
        phone = Person._required_text(phone, "Phone")

        if not re.fullmatch(r"\+?[0-9().\s-]+", phone):
            raise ValueError(
                "Phone can contain only digits, spaces, +, -, ( and )."
            )

        digits = re.sub(r"\D", "", phone)

        if not 7 <= len(digits) <= 15:
            raise ValueError("Phone must contain 7 to 15 digits.")

        return phone

    @staticmethod
    def _valid_email(email):
        # Check the basic format of an email address.
        email = Person._required_text(email, "Email")

        if not re.fullmatch(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            email
        ):
            raise ValueError(
                "Enter a valid email, such as alex@example.com."
            )

        return email

    # Update contact information with validation.
    def update_contact(self, name=None, phone=None, email=None):
        # Validate all new values before updating them.
        new_name = (
            self.name if name is None
            else self._required_text(name, "Name")
        )

        new_phone = (
            self.phone if phone is None
            else self._valid_phone(phone)
        )

        new_email = (
            self.email if email is None
            else self._valid_email(email)
        )

        self.name = new_name
        self.phone = new_phone
        self.email = new_email

    # Convert Person information into a dictionary for JSON storage.
    def to_dict(self):
        # Convert Person information into a dictionary.
        return {
            "person_id": self.person_id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email
        }


# PART 2: MEDICAL RECORD CLASS
# Stores diagnoses and prescriptions for a patient.

class MedicalRecord:

    def __init__(self):
        self.diagnoses = []
        self.prescriptions = []
    # Add a new diagnosis to the patient's record.
    def add_diagnosis(self, diagnosis):
        # Add a new diagnosis to the patient's record.
        diagnosis = Person._required_text(
            diagnosis, "Diagnosis"
        )
        self.diagnoses.append(diagnosis)
    # Add a new prescription to the patient's record.
    def add_prescription(self, medication_name, dosage, refills):
        # Add a medication with dosage and refill information.
        medication_name = Person._required_text(
            medication_name, "Medication name"
        )

        dosage = Person._required_text(dosage, "Dosage")
        # Validate that refills is a non-negative integer.
        if (
            isinstance(refills, bool)
            or not isinstance(refills, int)
            or refills < 0
        ):
            raise ValueError(
                "Refills must be a whole number of 0 or more."
            )

        # Avoid adding the same medication twice.
        for existing in self.prescriptions:
            if (
                existing["medication_name"].casefold()
                == medication_name.casefold()
            ):
                raise ValueError(
                    "This medication already exists. "
                    "Use Update Prescription."
                )
        # Add the new prescription to the list.
        self.prescriptions.append({
            "medication_name": medication_name,
            "dosage": dosage,
            "refills": refills
        })
    # Update an existing prescription's dosage and refills.
    def update_prescription(self, medication_name, dosage, refills):
        # Update the dosage and refills of an existing medication.
        medication_name = Person._required_text(
            medication_name, "Medication name"
        )

        dosage = Person._required_text(dosage, "Dosage")

        if (
            isinstance(refills, bool)
            or not isinstance(refills, int)
            or refills < 0
        ):
            raise ValueError(
                "Refills must be a whole number of 0 or more."
            )

        for prescription in self.prescriptions:
            if (
                prescription["medication_name"].casefold()
                == medication_name.casefold()
            ):
                prescription["dosage"] = dosage
                prescription["refills"] = refills
                return

        raise ValueError(
            "Medication not found. Add it before updating."
        )
    
    def to_dict(self):
        # Convert the medical record into JSON-compatible data.
        return {
            "diagnoses": list(self.diagnoses),
            "prescriptions": [
                dict(p) for p in self.prescriptions
            ]
        }


# PART 3: PATIENT CLASS
# Inherits from Person.
# Each patient has their own MedicalRecord object.

class Patient(Person):

    def __init__(
        self, person_id, name, phone, email,
        dob, medical_record=None
    ):
        # Call the constructor of the parent Person class.
        super().__init__(person_id, name, phone, email)

        self.dob = self._valid_dob(dob)
        # Validate that the medical_record is either None or a MedicalRecord object.
        if (
            medical_record is not None
            and not isinstance(medical_record, MedicalRecord)
        ): 
            raise TypeError(
                "medical_record must be a MedicalRecord object."
            )

        # Composition: each patient owns a medical record.
        if medical_record is None:
            self.medical_record = MedicalRecord()
        else:
            self.medical_record = medical_record

    # Static method to validate the date of birth format and ensure it is not in the future.
    @staticmethod
    def _valid_dob(dob):
        # Validate the date of birth.
        if isinstance(dob, date):
            birth_date = dob

        elif isinstance(dob, str):
            try:
                birth_date = date.fromisoformat(dob.strip())
            except ValueError:
                raise ValueError(
                    "Date of birth must be YYYY-MM-DD."
                ) from None

        else:
            raise ValueError(
                "Date of birth must be YYYY-MM-DD."
            )

        if birth_date > date.today():
            raise ValueError(
                "Date of birth cannot be in the future."
            )

        return birth_date.isoformat()
    # Update patient information, including name, phone, email, and date of birth.
    def update_info(
        self, name=None, phone=None,
        email=None, dob=None
    ):
        # Update patient information.
        new_dob = (
            self.dob if dob is None
            else self._valid_dob(dob)
        )

        self.update_contact(name, phone, email)
        self.dob = new_dob
    # Convert the patient information, including their medical record, into a dictionary for JSON storage.
    def to_dict(self):
        # Reuse Person's dictionary and add patient information.
        data = super().to_dict()

        data.update({
            "dob": self.dob,
            "medical_record": self.medical_record.to_dict()
        })

        return data


# PART 4: NURSE CLASS
# Inherits from Person.

class Nurse(Person):

    def __init__(
        self, person_id, name, phone, email, department
    ):
        super().__init__(person_id, name, phone, email)

        self.department = self._required_text(
            department, "Department"
        )
    # Convert the nurse's information, including their department, into a dictionary for JSON storage.
    def to_dict(self):
        # Add department information to Person's dictionary.
        data = super().to_dict()
        data["department"] = self.department

        return data


# PART 5: DOCTOR CLASS
# Inherits from Person.
# Supports aggregation by assigning existing Nurse objects.

class Doctor(Person):

    def __init__(
        self, person_id, name, phone, email,
        specialty, schedule=None
    ):
        super().__init__(person_id, name, phone, email)

        self.specialty = self._required_text(
            specialty, "Specialty"
        )
        # Validate that the schedule is a list of available-time descriptions or None.
        if schedule is None:
            schedule = []

        if not isinstance(schedule, list):
            raise ValueError(
                "Schedule must be a list of available-time descriptions."
            )

        self.schedule = [
            self._required_text(slot, "Schedule slot")
            for slot in schedule
        ]

        # Aggregation: Doctor stores references to Nurse objects.
        self.nurses = []
    # Assign an existing Nurse object to a doctor, ensuring that the nurse is not already assigned and is of the correct type.
    def assign_nurse(self, nurse):
        # Assign an existing Nurse object to a doctor.
        if not isinstance(nurse, Nurse):
            raise TypeError(
                "You can only assign a Nurse object to a doctor."
            )

        for existing in self.nurses:
            if existing.person_id == nurse.person_id:
                raise ValueError(
                    "This nurse is already assigned to this doctor."
                )

        self.nurses.append(nurse)
    # Remove an assignment without deleting the Nurse object.
    def remove_nurse(self, nurse_id):
        # Remove an assignment without deleting the Nurse object.
        nurse_id = self._required_text(nurse_id, "Nurse ID")

        for nurse in self.nurses:
            if nurse.person_id == nurse_id:
                self.nurses.remove(nurse)
                return

        raise ValueError(
            "Nurse is not assigned to this doctor."
        )
    # Convert the doctor's information, including their specialty, schedule, and assigned nurse IDs, into a dictionary for JSON storage.
    def to_dict(self):
        # Store Nurse IDs instead of duplicating full Nurse data.
        data = super().to_dict()

        data.update({
            "specialty": self.specialty,
            "schedule": list(self.schedule),
            "nurse_ids": [
                nurse.person_id for nurse in self.nurses
            ]
        })

        return data


# Developer B:
# Part 6: Admin Class
# Inherits from Person. Represents administrative staff who manage clinic operations.

class Administrator(Person):
    def __init__(self, person_id, name, phone, email, office_role):
        super().__init__(person_id, name, phone, email)
        self.office_role = self._required_text(office_role, "Office Role")
    # Method to manage clinic schedules, returning a string indicating the administrator's action.
    def manage_schedule(self):
        return f"Administrator {self.name} is updating clinic schedules."

    def to_dict(self):
        data = super().to_dict()
        data["office_role"] = self.office_role  # Fixed key to use underscore
        return data


# Part 7: Nurse Admin Class
# Inherits from both Nurse and Administrator classes.
class NurseAdministrator(Nurse, Administrator):
    def __init__(self, person_id, name, phone, email, department, office_role):
        # Initialize common information directly from Person.
        Person.__init__(self, person_id, name, phone, email)
        self.department = self._required_text(department, "Department")
        self.office_role = self._required_text(office_role, "Office Role")

    def to_dict(self):
        data = super().to_dict()
        data.update({
            "office_role": self.office_role,
            "role_type": "NurseAdministrator"
        })
        return data

# Part 8: Appointment Class
# Represents a scheduled appointment between a patient and a doctor.
class Appointment:
    def __init__(self, appointment_id, patient_id, doctor_id, date_time, status="Scheduled", summary = ""):
        self.appointment_id = Person._required_text(appointment_id, "Appointment ID")
        self.patient_id = Person._required_text(patient_id, "Patient ID")
        self.doctor_id = Person._required_text(doctor_id, "Doctor ID")
        self.date_time = Person._required_text(date_time, "Date Time")
        self.status = Person._required_text(status, "Status")
        self.summary = self.clean_summary(summary)

    # Static method to clean and validate the appointment summary, ensuring it is a string and stripping whitespace.
    @staticmethod
    def clean_summary(summary):
        if not isinstance(summary, str):
            raise ValueError("Appointment Summary must be text.")
        return summary.strip()

    def update_summary(self, new_summary):
        self.summary = self.clean_summary(new_summary)

    def update_status(self, new_status):
        self.status = Person._required_text(new_status, "Appointment Status")  # Fixed spelling typo

    def to_dict(self):
        return {
            "appointment_id": self.appointment_id,
            "patient_id": self.patient_id,
            "doctor_id": self.doctor_id,
            "date_time": self.date_time,
            "status": self.status,
            "summary": self.summary
            }

