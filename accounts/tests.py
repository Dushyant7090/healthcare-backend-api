from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from rest_framework.throttling import ScopedRateThrottle

User = get_user_model()


class AuthenticationTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.register_url = reverse("register")
        self.login_url = reverse("login")
        self.refresh_url = reverse("token_refresh")
        self.patients_url = reverse("patient-list")
        self.user_data = {
            "name": "Alice Tester",
            "email": "alice@example.com",
            "password": "StrongPassword123!",
        }

    def tearDown(self):
        cache.clear()

    def test_register_success(self):
        response = self.client.post(self.register_url, self.user_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["email"], "alice@example.com")
        self.assertEqual(response.data["name"], "Alice Tester")
        self.assertNotIn("password", response.data)

    def test_register_duplicate_email_case_insensitive_rejected(self):
        User.objects.create_user(**self.user_data)
        payload = {**self.user_data, "email": "ALICE@EXAMPLE.COM"}
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("email", response.data)

    def test_register_blank_name_rejected(self):
        payload = {**self.user_data, "name": "   "}
        response = self.client.post(self.register_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)

    def test_login_and_token_refresh_success(self):
        User.objects.create_user(**self.user_data)
        login_response = self.client.post(
            self.login_url,
            {"email": "alice@example.com", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", login_response.data)
        self.assertIn("refresh", login_response.data)

        refresh_response = self.client.post(
            self.refresh_url,
            {"refresh": login_response.data["refresh"]},
            format="json",
        )
        self.assertEqual(refresh_response.status_code, status.HTTP_200_OK)
        self.assertIn("access", refresh_response.data)

    def test_login_invalid_credentials_rejected(self):
        User.objects.create_user(**self.user_data)
        response = self.client.post(
            self.login_url,
            {"email": "alice@example.com", "password": "WrongPassword!"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_invalid_jwt_rejected_on_protected_endpoint(self):
        self.client.credentials(HTTP_AUTHORIZATION="Bearer invalid.jwt.token")
        response = self.client.get(self.patients_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_rate_limiting_enforced_after_threshold(self):
        User.objects.create_user(**self.user_data)
        with patch.dict(ScopedRateThrottle.THROTTLE_RATES, {"auth": "2/min"}):
            for _ in range(2):
                res = self.client.post(
                    self.login_url,
                    {"email": "alice@example.com", "password": "WrongPassword!"},
                    format="json",
                )
                self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

            throttled = self.client.post(
                self.login_url,
                {"email": "alice@example.com", "password": "WrongPassword!"},
                format="json",
            )
            self.assertEqual(throttled.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
