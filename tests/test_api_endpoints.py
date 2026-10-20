from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from apps.accounts.models import UserRole, SecurityClearance

User = get_user_model()


class APIEndpointsTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='api_test_user',
            password='Password123!',
            role=UserRole.ADMIN,
            clearance_level=SecurityClearance.TOP_SECRET
        )

    def test_unauthenticated_api_access(self):
        response = self.client.get('/api/contracts/')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_authenticated_contracts_list_api(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/contracts/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)

    def test_dashboard_stats_api(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.get('/api/dashboard/stats/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_contracts', response.data)
        self.assertIn('total_contract_value', response.data)
        self.assertIn('total_obligated', response.data)

    def test_openapi_schema_endpoint(self):
        response = self.client.get('/api/schema/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
