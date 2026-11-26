from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Patient

User = get_user_model()


class PatientAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email="usera@example.com",
            name="User A",
            password="StrongPassword123!",
        )
        self.user_b = User.objects.create_user(
            email="userb@example.com",
            name="User B",
            password="StrongPassword123!",
        )
        self.list_url = reverse("patient-list")
        self.patient_a = Patient.objects.create(
            name="Patient One",
            age=30,
            gender="female",
            address="123 Main St",
            phone="+919876543210",
            created_by=self.user_a,
        )
        self.detail_url_a = reverse("patient-detail", args=[self.patient_a.pk])

    def test_unauthenticated_access_rejected(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_create_patient_and_ownership_injection_prevented_sec_g8(self):
        """SEC-G8: created_by in request body must be ignored and set to auth user."""
        self.client.force_authenticate(user=self.user_a)
        payload = {
            "name": "Security Test Patient",
            "age": 35,
            "gender": "male",
            "address": "Security Test City",
            "phone": "+919876543210",
            "created_by": 999,
        }
        response = self.client.post(self.list_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["created_by"], self.user_a.id)
        self.assertNotEqual(response.data["created_by"], 999)

    def test_list_returns_only_authenticated_users_patients(self):
        Patient.objects.create(
            name="Patient Two",
            age=45,
            gender="male",
            address="456 Elm St",
            phone="+919876543211",
            created_by=self.user_b,
        )
        self.client.force_authenticate(user=self.user_a)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.patient_a.id)

    def test_update_and_delete_own_patient(self):
        self.client.force_authenticate(user=self.user_a)
        patch_res = self.client.patch(
            self.detail_url_a, {"age": 31}, format="json"
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data["age"], 31)

        del_res = self.client.delete(self.detail_url_a)
        self.assertEqual(del_res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Patient.objects.filter(pk=self.patient_a.pk).exists())

    def test_cross_user_access_returns_generic_404(self):
        self.client.force_authenticate(user=self.user_b)
        for method in (self.client.get, self.client.delete):
            response = method(self.detail_url_a)
            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
            self.assertEqual(response.data, {"detail": "Not found."})

        patch_res = self.client.patch(
            self.detail_url_a, {"name": "Hacked"}, format="json"
        )
        self.assertEqual(patch_res.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(patch_res.data, {"detail": "Not found."})

    def test_nonexistent_patient_returns_generic_404(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.get(reverse("patient-detail", args=[999999]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"detail": "Not found."})

    def test_validation_errors_preserved(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.post(
            self.list_url,
            {
                "name": "   ",
                "age": 150,
                "gender": "male",
                "phone": "invalid",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertIn("age", response.data)
        self.assertIn("address", response.data)
        self.assertIn("phone", response.data)
