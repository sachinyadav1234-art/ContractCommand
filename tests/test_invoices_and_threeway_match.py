from decimal import Decimal
from datetime import date
from django.test import TestCase
from django.contrib.auth import get_user_model

from apps.accounts.models import UserRole
from apps.vendors.models import Vendor, VendorStatus, BusinessType
from apps.contracts.models import Contract, ContractType, ContractStatus
from apps.orders.models import PurchaseOrder, POLineItem, ReceivingReport, POStatus
from apps.invoices.models import Invoice, InvoiceLineItem, InvoiceStatus, ThreeWayMatchStatus
from apps.payments.models import PaymentVoucher, PaymentMethod, PaymentStatus

User = get_user_model()


class ThreeWayMatchTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test_user', password='password123', role=UserRole.CONTRACT_MANAGER)
        self.vendor = Vendor.objects.create(
            legal_name='Apex Test Corp',
            cage_code='1T1T1',
            uei='APEXTEST1234',
            business_type=BusinessType.LARGE_PRIME,
            primary_contact_name='John Test',
            primary_contact_email='john@test.synth',
            primary_contact_phone='555-0199',
            address_line1='500 Defense Blvd',
            city='Reston',
            state='VA',
            postal_code='20190'
        )
        self.contract = Contract.objects.create(
            contract_number='TEST-26-C-0001',
            title='Radar Overhaul',
            contract_type=ContractType.FIRM_FIXED_PRICE,
            vendor=self.vendor,
            total_contract_value=Decimal('5000000.00'),
            obligated_amount=Decimal('5000000.00'),
            paid_amount=Decimal('0.00'),
            effective_date=date(2026, 1, 1),
            target_completion_date=date(2027, 1, 1),
            status=ContractStatus.ACTIVE
        )
        self.po = PurchaseOrder.objects.create(
            po_number='PO-TEST-001',
            contract=self.contract,
            vendor=self.vendor,
            issue_date=date(2026, 2, 1),
            delivery_deadline=date(2026, 5, 1),
            total_amount=Decimal('1000000.00'),
            status=POStatus.ISSUED
        )
        self.po_item = POLineItem.objects.create(
            po=self.po,
            item_number=1,
            description='Sensor Module Batch',
            quantity_ordered=Decimal('2.00'),
            unit_price=Decimal('500000.00'),
            total_price=Decimal('1000000.00')
        )
        self.rr = ReceivingReport.objects.create(
            report_number='DD250-TEST-001',
            purchase_order=self.po,
            inspection_location='NAS Pax River',
            received_date=date(2026, 4, 15),
            quantity_accepted=Decimal('2.00'),
            quantity_rejected=Decimal('0.00'),
            conforms_to_spec=True,
            inspector_officer=self.user
        )

    def test_three_way_match_pass(self):
        # Invoice matching exactly PO and Contract
        invoice = Invoice.objects.create(
            invoice_number='INV-MATCH-PASS',
            contract=self.contract,
            purchase_order=self.po,
            vendor=self.vendor,
            invoice_date=date(2026, 4, 20),
            due_date=date(2026, 5, 20),
            amount_billed=Decimal('1000000.00'),
            status=InvoiceStatus.SUBMITTED
        )
        InvoiceLineItem.objects.create(
            invoice=invoice,
            description='Sensor Module Batch',
            quantity_billed=Decimal('2.00'),
            unit_price=Decimal('500000.00'),
            total_price=Decimal('1000000.00')
        )

        result = invoice.run_three_way_match()
        self.assertTrue(result)
        self.assertEqual(invoice.three_way_match_status, ThreeWayMatchStatus.MATCHED_VALID)
        self.assertEqual(invoice.variance_amount, Decimal('0.00'))

    def test_three_way_match_variance_detected(self):
        # Invoice exceeding PO total
        invoice_bad = Invoice.objects.create(
            invoice_number='INV-VARIANCE-FAIL',
            contract=self.contract,
            purchase_order=self.po,
            vendor=self.vendor,
            invoice_date=date(2026, 4, 20),
            due_date=date(2026, 5, 20),
            amount_billed=Decimal('1500000.00'), # Exceeds PO total of $1,000,000
            status=InvoiceStatus.SUBMITTED
        )
        InvoiceLineItem.objects.create(
            invoice=invoice_bad,
            description='Overbilled items',
            quantity_billed=Decimal('3.00'),
            unit_price=Decimal('500000.00'),
            total_price=Decimal('1500000.00')
        )

        result = invoice_bad.run_three_way_match()
        self.assertFalse(result)
        self.assertEqual(invoice_bad.three_way_match_status, ThreeWayMatchStatus.VARIANCE_DETECTED)
        self.assertEqual(invoice_bad.variance_amount, Decimal('500000.00'))
        self.assertIn("exceeds PO", invoice_bad.variance_details)

    def test_payment_disbursement_execution(self):
        invoice = Invoice.objects.create(
            invoice_number='INV-PAID-TEST',
            contract=self.contract,
            purchase_order=self.po,
            vendor=self.vendor,
            invoice_date=date(2026, 4, 20),
            due_date=date(2026, 5, 20),
            amount_billed=Decimal('1000000.00'),
            status=InvoiceStatus.APPROVED_FOR_PAYMENT
        )
        voucher = PaymentVoucher.objects.create(
            voucher_number='PV-TEST-001',
            invoice=invoice,
            amount=Decimal('1000000.00'),
            payment_date=date(2026, 5, 1),
            payment_method=PaymentMethod.EFT_ACH,
            status=PaymentStatus.SCHEDULED
        )

        voucher.record_disbursement(authorized_user=self.user)
        self.assertEqual(voucher.status, PaymentStatus.DISBURSED)
        invoice.refresh_from_db()
        self.assertEqual(invoice.status, InvoiceStatus.PAID)
        self.contract.refresh_from_db()
        self.assertEqual(self.contract.paid_amount, Decimal('1000000.00'))
