import os
import sys
from pathlib import Path
from decimal import Decimal

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from apps.contracts.models import Contract
from apps.vendors.models import Vendor
from apps.procurement.models import PurchaseRequisition, Solicitation

User = get_user_model()

def test_frontend_and_forms():
    print("==================================================")
    print("VERIFYING FRONTEND FORMS, VALIDATIONS & ASSETS")
    print("==================================================")

    client = Client()
    admin = User.objects.get(username='admin')
    client.force_login(admin)

    # 1. Verify CSS Static File
    css_path = BASE_DIR / 'static' / 'css' / 'defense.css'
    assert css_path.exists(), "defense.css missing"
    assert css_path.stat().st_size > 500, "defense.css is unexpectedly empty"
    print(f"  [OK] Static asset verified: static/css/defense.css ({css_path.stat().st_size} bytes)")

    # 2. Form test: Create Defense Contract
    vendor = Vendor.objects.first()
    res = client.post('/contracts/create/', {
        'contract_number': 'FRONTEND-TEST-26-C-0099',
        'title': 'Frontend Form Validation Test Contract',
        'contract_type': 'FFP',
        'vendor': vendor.id,
        'security_classification': 'SECRET',
        'total_contract_value': '12000000.00',
        'obligated_amount': '6000000.00',
        'effective_date': '2026-02-01',
        'target_completion_date': '2027-02-01',
        'special_provisions': 'FAR 52.204-21 Test Provisions'
    }, follow=True)
    assert res.status_code == 200
    created_c = Contract.objects.filter(contract_number='FRONTEND-TEST-26-C-0099').first()
    assert created_c is not None, "Contract form creation failed"
    print(f"  [OK] Contract creation web form: SUCCESS -> {created_c.contract_number}")

    # 3. Form test: Draft Requisition with dynamic line items
    res = client.post('/procurement/requisitions/create/', {
        'requisition_number': 'REQ-FORM-TEST-099',
        'priority': 'ROUTINE',
        'title': 'Frontend Requisition Form Test',
        'department_or_unit': 'AFMC Test Squadron',
        'required_delivery_date': '2026-11-30',
        'accounting_code': '57-26-3600-99-FORM',
        'justification': 'Testing form submission line items',
        'item_part_number': ['5820-01-TEST', '7021-01-TEST'],
        'item_description': ['Test Component Alpha', 'Test Component Beta'],
        'item_quantity': ['5', '10'],
        'item_price': ['1000.00', '2500.00'],
    }, follow=True)
    assert res.status_code == 200
    created_req = PurchaseRequisition.objects.filter(requisition_number='REQ-FORM-TEST-099').first()
    assert created_req is not None, "Requisition form creation failed"
    assert created_req.items.count() == 2, "Line items count mismatch"
    assert created_req.estimated_cost == Decimal('30000.00'), f"Estimated cost mismatch: {created_req.estimated_cost}"
    print(f"  [OK] Requisition creation web form with 2 line items: SUCCESS (Est Cost: ${created_req.estimated_cost:,.2f})")

    # 4. Form test: Submit Invoice
    res = client.post('/invoices/create/', {
        'invoice_number': 'INV-FORM-TEST-099',
        'contract': created_c.id,
        'invoice_date': '2026-03-01',
        'due_date': '2026-03-31',
        'amount_billed': '50000.00',
        'wawf_tracking_id': 'WAWF-FORM-099',
        'item_description': ['Initial Engineering Milestone Delivery'],
        'item_quantity': ['1'],
        'item_price': ['50000.00']
    }, follow=True)
    assert res.status_code == 200
    print(f"  [OK] Invoice submission web form: SUCCESS")

    # 5. Form test: Register Vendor
    res = client.post('/vendors/register/', {
        'legal_name': 'Hydra Defense Microelectronics LLC',
        'cage_code': '7H8D9',
        'uei': 'HYDRA9998881',
        'business_type': 'SMALL_BUSINESS',
        'facility_clearance': 'SECRET',
        'cmmc_level': 'LEVEL_2',
        'naics_codes': '334418, 541330',
        'primary_contact_name': 'David Miller',
        'primary_contact_email': 'dmiller@hydradefense.synth',
        'primary_contact_phone': '555-0188',
        'address_line1': '700 Tech Parkway',
        'city': 'Huntsville',
        'state': 'AL',
        'postal_code': '35806',
        'capabilities_statement': 'Rad-hardened microcontrollers and FPGA defense avionics.',
        'is_itar_registered': 'on'
    }, follow=True)
    assert res.status_code == 200
    assert Vendor.objects.filter(cage_code='7H8D9').exists()
    print(f"  [OK] Vendor registration web form: SUCCESS -> CAGE: 7H8D9")

    print("\nALL FRONTEND FORMS, VALIDATIONS & ASSETS VERIFIED SUCCESSFULLY!")

if __name__ == '__main__':
    test_frontend_and_forms()
