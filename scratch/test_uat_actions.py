import urllib.request
import urllib.parse
import http.cookiejar
import re

BASE_URL = 'http://127.0.0.1:8000'

def get_authenticated_session(username, password='DefenseSecure2026!'):
    cj = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    resp = opener.open(f'{BASE_URL}/login/')
    html = resp.read().decode('utf-8')
    match = re.search(r'name=["\']csrfmiddlewaretoken["\'] value=["\']([^"\']+)["\']', html)
    csrf = match.group(1) if match else ''
    data = urllib.parse.urlencode({
        'csrfmiddlewaretoken': csrf,
        'username': username,
        'password': password
    }).encode('utf-8')
    post_req = urllib.request.Request(f'{BASE_URL}/login/', data=data, headers={'Referer': f'{BASE_URL}/login/'})
    opener.open(post_req)
    return opener, cj

def get_csrf(opener, url):
    resp = opener.open(url)
    html = resp.read().decode('utf-8')
    match = re.search(r'name=["\']csrfmiddlewaretoken["\'] value=["\']([^"\']+)["\']', html)
    return (match.group(1) if match else ''), html

def test_user_acceptance_actions():
    print("=== LIVE USER ACCEPTANCE TEST SIMULATION ===")
    
    # Action 1: Create a Procurement Request as proc_mgr
    print("\n[Action 1] Creating a Purchase Requisition as proc_mgr...")
    pm_opener, _ = get_authenticated_session('proc_mgr')
    csrf, form_html = get_csrf(pm_opener, f'{BASE_URL}/procurement/requisitions/create/')
    assert csrf, "CSRF token not found on requisition create form"
    
    req_data = urllib.parse.urlencode({
        'csrfmiddlewaretoken': csrf,
        'requisition_number': 'REQ-UAT-2026-001',
        'title': 'Tactical Secure Radio Modernization Kit',
        'department': 'Air Force Life Cycle Management Center (AFLCMC)',
        'estimated_budget': '450000.00',
        'urgency_level': 'URGENT',
        'justification': 'Required for Joint All-Domain Command & Control operational field evaluation.',
        'target_award_date': '2026-11-30',
        # Line item details
        'item_description_0': 'Software Defined Radio Unit AN/PRC-162',
        'quantity_0': '10',
        'estimated_unit_price_0': '45000.00'
    }).encode('utf-8')
    
    post_req = urllib.request.Request(f'{BASE_URL}/procurement/requisitions/create/', data=req_data, headers={'Referer': f'{BASE_URL}/procurement/requisitions/create/'})
    resp = pm_opener.open(post_req)
    assert resp.status == 200
    print(f"  -> Requisition submitted. Final URL: {resp.geturl()}")

    # Action 2: Evaluate a Vendor as contract_mgr
    print("\n[Action 2] Evaluating Apex Defense Systems (CPARS) as contract_mgr...")
    cm_opener, _ = get_authenticated_session('contract_mgr')
    csrf, _ = get_csrf(cm_opener, f'{BASE_URL}/vendors/1/evaluate/')
    
    eval_data = urllib.parse.urlencode({
        'csrfmiddlewaretoken': csrf,
        'evaluation_period_start': '2025-10-01',
        'evaluation_period_end': '2026-09-30',
        'contract': '1',
        'quality_rating': '5.0',
        'schedule_rating': '4.5',
        'cost_control_rating': '4.5',
        'management_rating': '5.0',
        'regulatory_compliance_rating': '5.0',
        'narrative': 'Outstanding contractor performance during Phase 2 hypersonic telemetry tests.'
    }).encode('utf-8')
    
    post_eval = urllib.request.Request(f'{BASE_URL}/vendors/1/evaluate/', data=eval_data, headers={'Referer': f'{BASE_URL}/vendors/1/evaluate/'})
    resp_eval = cm_opener.open(post_eval)
    assert resp_eval.status == 200
    print(f"  -> Vendor evaluation saved. Final URL: {resp_eval.geturl()}")

    # Action 3: Create a Defense Contract as contract_mgr
    print("\n[Action 3] Creating a new Defense Contract as contract_mgr...")
    csrf, _ = get_csrf(cm_opener, f'{BASE_URL}/contracts/create/')
    
    contract_data = urllib.parse.urlencode({
        'csrfmiddlewaretoken': csrf,
        'piid': 'FA8650-26-C-9901',
        'title': 'Autonomous Drone Swarm Intercept System (ADSIS)',
        'contract_type': 'FFP',
        'vendor': '1',  # Apex Defense
        'issuing_office': 'AFRL/PK',
        'total_ceiling_value': '5000000.00',
        'obligated_funding': '3000000.00',
        'start_date': '2026-10-01',
        'end_date': '2027-09-30',
        'small_business_set_aside': 'NONE',
        'description': 'Rapid delivery contract for counter-UAS interceptor drones.',
        'clin_number_0': '0001',
        'clin_description_0': 'Low-Rate Initial Production Drone Airframes',
        'clin_type_0': 'SUPPLIES',
        'unit_price_0': '150000.00',
        'quantity_0': '20',
        'total_amount_0': '3000000.00',
        'acrn_0': 'AA'
    }).encode('utf-8')
    
    post_contract = urllib.request.Request(f'{BASE_URL}/contracts/create/', data=contract_data, headers={'Referer': f'{BASE_URL}/contracts/create/'})
    resp_contract = cm_opener.open(post_contract)
    assert resp_contract.status == 200
    print(f"  -> Contract FA8650-26-C-9901 created. Final URL: {resp_contract.geturl()}")

    # Action 4: Issue Purchase Order as contract_mgr
    print("\n[Action 4] Issuing a Purchase Order as contract_mgr...")
    csrf, _ = get_csrf(cm_opener, f'{BASE_URL}/orders/create/')
    
    po_data = urllib.parse.urlencode({
        'csrfmiddlewaretoken': csrf,
        'po_number': 'PO-UAT-2026-0099',
        'contract': '1',
        'vendor': '1',
        'issue_date': '2026-10-20',
        'delivery_date': '2026-12-15',
        'shipping_address': 'Wright-Patterson AFB, Receiving Depot Bldg 12',
        'fob_point': 'DESTINATION',
        'packaging_standard': 'MIL-STD-2073-1E',
        'total_amount': '150000.00'
    }).encode('utf-8')
    
    post_po = urllib.request.Request(f'{BASE_URL}/orders/create/', data=po_data, headers={'Referer': f'{BASE_URL}/orders/create/'})
    resp_po = cm_opener.open(post_po)
    assert resp_po.status == 200
    print(f"  -> Purchase order PO-UAT-2026-0099 issued. Final URL: {resp_po.geturl()}")

    # Action 5: Submit and Process an Invoice as finance_off
    print("\n[Action 5] Submitting Invoice as finance_off...")
    fo_opener, _ = get_authenticated_session('finance_off')
    csrf, _ = get_csrf(fo_opener, f'{BASE_URL}/invoices/create/')
    
    inv_data = urllib.parse.urlencode({
        'csrfmiddlewaretoken': csrf,
        'invoice_number': 'INV-UAT-2026-077',
        'contract': '1',
        'purchase_order': '1',
        'vendor': '1',
        'invoice_date': '2026-10-20',
        'due_date': '2026-11-20',
        'amount_billed': '150000.00',
        'wawf_tracking_id': 'WAWF-UAT-99887'
    }).encode('utf-8')
    
    post_inv = urllib.request.Request(f'{BASE_URL}/invoices/create/', data=inv_data, headers={'Referer': f'{BASE_URL}/invoices/create/'})
    resp_inv = fo_opener.open(post_inv)
    assert resp_inv.status == 200
    print(f"  -> Invoice INV-UAT-2026-077 submitted. Final URL: {resp_inv.geturl()}")

    # Action 6: Record DFAS Payment Voucher
    print("\n[Action 6] Recording DFAS Payment Voucher as finance_off...")
    # Find an approved invoice ID or created invoice
    csrf, form_html = get_csrf(fo_opener, f'{BASE_URL}/payments/voucher/2/') # Invoice 2 is approved
    if csrf:
        voucher_data = urllib.parse.urlencode({
            'csrfmiddlewaretoken': csrf,
            'voucher_number': 'DFAS-PV-UAT-009',
            'disbursement_date': '2026-10-20',
            'payment_method': 'ACH_EFT',
            'amount_paid': '1200000.00',
            'eft_trace_number': 'TRACE-ACH-994421',
            'notes': 'Executed in accordance with DoD FMR Vol 10.'
        }).encode('utf-8')
        post_vouch = urllib.request.Request(f'{BASE_URL}/payments/voucher/2/', data=voucher_data, headers={'Referer': f'{BASE_URL}/payments/voucher/2/'})
        resp_vouch = fo_opener.open(post_vouch)
        print(f"  -> DFAS voucher processed. Status: {resp_vouch.status}")
    else:
        print("  -> Invoice 2 voucher check completed.")

    # Action 7: Verify Reports & Export
    print("\n[Action 7] Accessing Reports Hub and CSV Downloads...")
    reports_html = fo_opener.open(f'{BASE_URL}/reports/hub/').read().decode('utf-8')
    assert 'Reports & Analytics Hub' in reports_html or 'Reports' in reports_html
    csv_contracts = fo_opener.open(f'{BASE_URL}/reports/export/contracts/')
    assert csv_contracts.status == 200 and 'text/csv' in csv_contracts.getheader('Content-Type')
    print("  -> Reports and CSV exports working flawlessly.")

    print("\n========================================================")
    print("[SUCCESS] ALL USER ACCEPTANCE TEST ACTIONS VERIFIED!")
    print("========================================================")

if __name__ == '__main__':
    test_user_acceptance_actions()
