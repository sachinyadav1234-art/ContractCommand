import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

User = get_user_model()

def test_pages():
    client = Client()

    # 1. Login page (unauthenticated)
    res = client.get('/login/')
    assert res.status_code == 200, f"Login page failed: {res.status_code}"
    print("[PASS] Login page HTTP 200")

    # 2. Login as admin
    login_success = client.login(username='admin', password='DefenseSecure2026!')
    assert login_success, "Admin login failed"
    print("[PASS] Admin login successful")

    # 3. Check Dashboard
    res = client.get('/dashboard/')
    assert res.status_code == 200, f"Dashboard failed: {res.status_code}"
    assert b"Contract" in res.content
    print("[PASS] Dashboard HTTP 200")

    # 4. Check Contracts
    res = client.get('/contracts/')
    assert res.status_code == 200
    assert b"FA8650-26-C-1042" in res.content
    print("[PASS] Contracts List HTTP 200 with contract FA8650-26-C-1042")

    res = client.get('/contracts/1/')
    assert res.status_code == 200
    print("[PASS] Contract Detail HTTP 200")

    # 5. Check Procurement
    res = client.get('/procurement/plans/')
    assert res.status_code == 200
    print("[PASS] Procurement Plans HTTP 200")

    res = client.get('/procurement/requisitions/')
    assert res.status_code == 200
    assert b"REQ-2026-0412" in res.content
    print("[PASS] Requisitions List HTTP 200")

    res = client.get('/procurement/solicitations/')
    assert res.status_code == 200
    print("[PASS] Solicitations List HTTP 200")

    # 6. Check Vendors
    res = client.get('/vendors/')
    assert res.status_code == 200
    assert b"Apex Defense" in res.content
    print("[PASS] Vendors List HTTP 200")

    res = client.get('/vendors/1/')
    assert res.status_code == 200
    print("[PASS] Vendor Detail HTTP 200")

    # 7. Check Purchase Orders
    res = client.get('/orders/')
    assert res.status_code == 200
    assert b"PO-2026-0108" in res.content
    print("[PASS] Orders List HTTP 200")

    res = client.get('/orders/1/')
    assert res.status_code == 200
    print("[PASS] Order Detail HTTP 200")

    # 8. Check Invoices & 3-Way Match
    res = client.get('/invoices/')
    assert res.status_code == 200
    assert b"INV-2026-0041" in res.content
    print("[PASS] Invoices List HTTP 200")

    res = client.get('/invoices/1/')
    assert res.status_code == 200
    print("[PASS] Invoice Detail HTTP 200")

    # 9. Check Payments & Budget
    res = client.get('/payments/')
    assert res.status_code == 200
    print("[PASS] Payments List HTTP 200")

    res = client.get('/payments/budget/')
    assert res.status_code == 200
    print("[PASS] Budget Ledger HTTP 200")

    # 10. Check Approvals
    res = client.get('/approvals/')
    assert res.status_code == 200
    print("[PASS] Approvals Queue HTTP 200")

    # 11. Check Audit Logs
    res = client.get('/audit/')
    assert res.status_code == 200
    assert b"SHA-256" in res.content
    print("[PASS] DCAA Audit Trail HTTP 200")

    # 12. Check Reports Hub
    res = client.get('/reports/hub/')
    assert res.status_code == 200
    print("[PASS] Reports Hub HTTP 200")

    # 13. Check Notifications
    res = client.get('/notifications/')
    assert res.status_code == 200
    print("[PASS] Notifications HTTP 200")

    # 14. Check DRF API
    res = client.get('/api/dashboard/stats/')
    assert res.status_code == 200
    print("[PASS] API Dashboard Stats HTTP 200")

    res = client.get('/api/contracts/')
    assert res.status_code == 200
    print("[PASS] API Contracts HTTP 200")

    res = client.get('/api/docs/')
    assert res.status_code == 200
    print("[PASS] Swagger UI HTTP 200")

    print("\nALL 20 VERIFICATION CHECKS COMPLETED SUCCESSFULLY!")

if __name__ == '__main__':
    test_pages()
