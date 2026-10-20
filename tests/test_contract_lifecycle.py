from decimal import Decimal
from datetime import date
from django.test import TestCase
from django.contrib.auth import get_user_model

from apps.accounts.models import UserRole
from apps.vendors.models import Vendor, VendorStatus, BusinessType
from apps.contracts.models import (
    Contract, ContractLineItem, ContractAmendment, ContractMilestone,
    ContractType, ContractStatus, CLINType, AmendmentType, MilestoneStatus
)

User = get_user_model()


class ContractLifecycleTestCase(TestCase):
    def setUp(self):
        self.co = User.objects.create_user(
            username='co_test',
            password='Password123!',
            role=UserRole.CONTRACT_MANAGER
        )
        self.vendor = Vendor.objects.create(
            legal_name='Test Defense Aerospace',
            cage_code='9Z9Z9',
            uei='TESTUEI12345',
            business_type=BusinessType.LARGE_PRIME,
            facility_clearance='SECRET',
            primary_contact_name='Jane Doe',
            primary_contact_email='jane@test.synth',
            primary_contact_phone='555-0100',
            address_line1='100 Airfield Rd',
            city='Dayton',
            state='OH',
            postal_code='45433',
            status=VendorStatus.ACTIVE_CLEARED
        )
        self.contract = Contract.objects.create(
            contract_number='FA8650-26-C-9999',
            title='Avionics Integration Testbed',
            contract_type=ContractType.FIRM_FIXED_PRICE,
            vendor=self.vendor,
            contracting_officer=self.co,
            total_contract_value=Decimal('10000000.00'),
            obligated_amount=Decimal('6000000.00'),
            paid_amount=Decimal('3000000.00'),
            effective_date=date(2026, 1, 1),
            target_completion_date=date(2027, 1, 1),
            status=ContractStatus.ACTIVE
        )

    def test_contract_calculations(self):
        # remaining ceiling: 10M - 6M = 4M
        self.assertEqual(self.contract.remaining_ceiling, Decimal('4000000.00'))
        # remaining unpaid obligation: 6M - 3M = 3M
        self.assertEqual(self.contract.remaining_unpaid_obligation, Decimal('3000000.00'))
        # burn rate: 3M / 10M = 30.0%
        self.assertEqual(self.contract.burn_rate_percent, 30.0)

    def test_clin_creation(self):
        clin = ContractLineItem.objects.create(
            contract=self.contract,
            clin_number='0001',
            title='Radar Subsystems',
            description='Test LRUs',
            clin_type=CLINType.SUPPLIES,
            quantity=Decimal('4.00'),
            unit_price=Decimal('500000.00'),
            total_price=Decimal('0.00')
        )
        self.assertEqual(clin.total_price, Decimal('2000000.00'))

    def test_contract_modification(self):
        mod = ContractAmendment.objects.create(
            contract=self.contract,
            amendment_number='P00001',
            amendment_type=AmendmentType.FUNDING_ACTION,
            effective_date=date(2026, 5, 1),
            value_change=Decimal('1000000.00'),
            scope_description='Incremental funding addition',
            justification='Authority FAR 43.103',
            approved_by=self.co,
            is_executed=True
        )
        # Apply update
        self.contract.obligated_amount += mod.value_change
        self.contract.save()
        self.assertEqual(self.contract.obligated_amount, Decimal('7000000.00'))
        self.assertEqual(self.contract.remaining_ceiling, Decimal('3000000.00'))
