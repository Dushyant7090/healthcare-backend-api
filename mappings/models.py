
from django.db import models

from patients.models import Patient
from doctors.models import Doctor


class PatientDoctorMapping(models.Model):

    # Patient assigned to a doctor
    patient = models.ForeignKey(
        Patient,
        on_delete=models.CASCADE,
        related_name="doctor_mappings"
    )

    # Doctor assigned to a patient
    doctor = models.ForeignKey(
        Doctor,
        on_delete=models.CASCADE,
        related_name="patient_mappings"
    )

    # Assignment timestamp
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:

        # Prevent duplicate patient-doctor assignments
        constraints = [
            models.UniqueConstraint(
                fields=["patient", "doctor"],
                name="unique_patient_doctor_mapping"
            )
        ]

        ordering = ["-assigned_at"]

    def __str__(self):

        return f"{self.patient.name} - {self.doctor.name}"
