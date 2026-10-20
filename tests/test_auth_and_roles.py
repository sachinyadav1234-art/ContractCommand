from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.accounts.models import UserRole, SecurityClearance

User = get_user_model()


class AuthAndRBACTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(
            username='admin_test',
            password='TestPassword123!',
            role=UserRole.ADMIN,
            clearance_level=SecurityClearance.TOP_SECRET
        )
        self.contract_mgr = User.objects.create_user(
            username='co_test',
            password='TestPassword123!',
            role=UserRole.CONTRACT_MANAGER,
            clearance_level=SecurityClearance.SECRET
        )
        self.vendor_user = User.objects.create_user(
            username='vendor_test',
            password='TestPassword123!',
            role=UserRole.VENDOR,
            clearance_level=SecurityClearance.UNCLASSIFIED
        )

    def test_user_role_properties(self):
        self.assertTrue(self.admin.is_admin_role)
        self.assertTrue(self.admin.is_contract_manager)
        self.assertTrue(self.contract_mgr.is_contract_manager)
        self.assertFalse(self.contract_mgr.is_admin_role)
        self.assertTrue(self.vendor_user.is_vendor_rep)

    def test_login_success(self):
        response = self.client.post(reverse('login'), {
            'username': 'admin_test',
            'password': 'TestPassword123!'
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard'))

    def test_login_failure(self):
        response = self.client.post(reverse('login'), {
            'username': 'admin_test',
            'password': 'WrongPassword!'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid CAC / Defense Username or Password')

    def test_unauthenticated_redirect(self):
        response = self.client.get(reverse('contracts_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/login/', response.url)
