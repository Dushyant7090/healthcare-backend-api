from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Doctor

User = get_user_model()


class DoctorAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(
            email="doc_usera@example.com",
            name="User A",
            password="StrongPassword123!",
        )
        self.user_b = User.objects.create_user(
            email="doc_userb@example.com",
            name="User B",
            password="StrongPassword123!",
        )
        self.list_url = reverse("doctor-list")
        self.doctor = Doctor.objects.create(
            name="Dr. Strange",
            specialization="Neurosurgery",
            email="strange@hospital.com",
            phone="+919876543210",
        )
        self.detail_url = reverse("doctor-detail", args=[self.doctor.pk])

    def test_unauthenticated_access_rejected(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_crud_and_shared_directory_behavior(self):
        self.client.force_authenticate(user=self.user_a)
        create_res = self.client.post(
            self.list_url,
            {
                "name": "Dr. House",
                "specialization": "Diagnostics",
                "email": "house@hospital.com",
                "phone": "+919876543212",
            },
            format="json",
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)

        # Shared directory (F-01): another authenticated user can list and update
        self.client.force_authenticate(user=self.user_b)
        list_res = self.client.get(self.list_url)
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data), 2)

        patch_res = self.client.patch(
            self.detail_url, {"specialization": "Cardiology"}, format="json"
        )
        self.assertEqual(patch_res.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_res.data["specialization"], "Cardiology")

    def test_nonexistent_doctor_returns_generic_404(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.get(reverse("doctor-detail", args=[999999]))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"detail": "Not found."})

    def test_duplicate_email_and_blank_fields_rejected(self):
        self.client.force_authenticate(user=self.user_a)
        response = self.client.post(
            self.list_url,
            {
                "name": "   ",
                "specialization": "   ",
                "email": "STRANGE@HOSPITAL.COM",
                "phone": "bad",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertIn("specialization", response.data)
        self.assertIn("email", response.data)
        self.assertIn("phone", response.data)
