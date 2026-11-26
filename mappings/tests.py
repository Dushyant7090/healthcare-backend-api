from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from doctors.models import Doctor
from patients.models import Patient
from .models import PatientDoctorMapping

User = get_user_model()


class MappingAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email="map_usera@example.com",
            name="User A",
            password="StrongPassword123!",
        )
        self.user_b = User.objects.create_user(
            email="map_userb@example.com",
            name="User B",
            password="StrongPassword123!",
        )
        self.patient_a = Patient.objects.create(
            name="Patient A",
            age=28,
            gender="female",
            address="City A",
            phone="+919876543210",
            created_by=self.user_a,
        )
        self.patient_b = Patient.objects.create(
            name="Patient B",
            age=40,
            gender="male",
            address="City B",
            phone="+919876543211",
            created_by=self.user_b,
        )
        self.doctor = Doctor.objects.create(
            name="Dr. Who",
            specialization="General Medicine",
            email="who@hospital.com",
            phone="+919876543212",
        )
        self.list_create_url = reverse("mapping-list-create")

    def test_unauthenticated_access_rejected(self):
        response = self.client.get(self.list_create_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_list_retrieve_and_delete_mapping(self):
        self.client.force_authenticate(user=self.user_a)
        create_res = self.client.post(
            self.list_create_url,
            {"patient": self.patient_a.id, "doctor": self.doctor.id},
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        mapping_id = create_res.data["id"]

        list_res = self.client.get(self.list_create_url)
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 1)

        patient_mappings_url = reverse(
            "mapping-detail-delete", args=[self.patient_a.id]
        )
        patient_res = self.client.get(patient_mappings_url)
        self.assertEqual(patient_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(patient_res.data), 1)

        delete_url = reverse("mapping-detail-delete", args=[mapping_id])
        del_res = self.client.delete(delete_url)
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(PatientDoctorMapping.objects.filter(pk=mapping_id).exists())

    def test_duplicate_mapping_prevented(self):
        PatientDoctorMapping.objects.create(
            patient=self.patient_a, doctor=self.doctor
        )
        self.client.force_authenticate(user=self.user_a)
        response = self.client.post(
            self.list_create_url,
            {"patient": self.patient_a.id, "doctor": self.doctor.id},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("non_field_errors", response.data)

    def test_cross_user_mapping_creation_and_access_blocked(self):
        mapping_a = PatientDoctorMapping.objects.create(
            patient=self.patient_a, doctor=self.doctor
        )
        self.client.force_authenticate(user=self.user_b)

        # Cannot assign doctor to another user's patient
        create_res = self.client.post(
            self.list_create_url,
            {"patient": self.patient_a.id, "doctor": self.doctor.id},
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_400_BAD_REQUEST)

        # List excludes other user's mappings
        list_res = self.client.get(self.list_create_url)
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 0)

        # Cannot retrieve other user's patient mappings -> generic 404
        get_res = self.client.get(
            reverse("mapping-detail-delete", args=[self.patient_a.id])
        )
        self.assertEqual(get_res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(get_res.data, {"detail": "Not found."})

        # Cannot delete other user's mapping -> generic 404
        del_res = self.client.delete(
            reverse("mapping-detail-delete", args=[mapping_a.id])
        )
        self.assertEqual(del_res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(del_res.data, {"detail": "Not found."})
