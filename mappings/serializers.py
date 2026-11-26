
from rest_framework import serializers

from .models import PatientDoctorMapping
from patients.models import Patient


class PatientDoctorMappingSerializer(serializers.ModelSerializer):

    class Meta:

        model = PatientDoctorMapping

        fields = [
            "id",
            "patient",
            "doctor",
            "assigned_at"
        ]

        read_only_fields = [
            "id",
            "assigned_at"
        ]

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        request = self.context.get("request")

        # Users can assign doctors only to their own patients
        if request and request.user.is_authenticated:

            self.fields["patient"].queryset = Patient.objects.filter(
                created_by=request.user
            )

    def validate(self, attrs):

        patient = attrs.get("patient")
        doctor = attrs.get("doctor")

        # Prevent duplicate assignments
        if PatientDoctorMapping.objects.filter(
            patient=patient,
            doctor=doctor
        ).exists():

            raise serializers.ValidationError({
                "doctor": "This doctor is already assigned to this patient."
            })

        return attrs
