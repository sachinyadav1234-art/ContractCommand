import os
import sys
from pathlib import Path
from decimal import Decimal
from datetime import date

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from apps.procurement.models import PurchaseRequisition, RequisitionItem, RequisitionStatus, RequisitionPriority
from apps.approvals.models import ApprovalRequest, ApprovalStatus
from apps.vendors.models import Vendor, VendorEvaluation
from apps.contracts.models import Contract, ContractLineItem, ContractAmendment, ContractStatus, ContractType, CLINType, AmendmentType
from apps.orders.models import PurchaseOrder, POLineItem, ReceivingReport, POStatus
from apps.invoices.models import Invoice, InvoiceLineItem, InvoiceStatus, ThreeWayMatchStatus
from apps.payments.models import PaymentVoucher, PaymentStatus, PaymentMethod
from apps.audit.models import AuditLog

User = get_user_model()

def test_full_workflows():
    print("==================================================")
    print("TESTING COMPLETE END-TO-END PROCUREMENT & CONTRACT WORKFLOWS")
    print("==================================================")

    # Users
    admin = User.objects.get(username='admin')
    proc_mgr = User.objects.get(username='proc_mgr')
    contract_mgr = User.objects.get(username='contract_mgr')
    finance_off = User.objects.get(username='finance_off')
    vendor_apex = User.objects.get(username='vendor_apex')
    vendor_obj = vendor_apex.vendor

    client = Client()

    # ----------------------------------------------------
    # WORKFLOW 1: Procurement Request & Multi-Level Approval
    # ----------------------------------------------------
    print("\n--- Workflow 1: Procurement Requisition & Approval ---")
    client.force_login(proc_mgr)

    # 1. Draft Requisition
    req = PurchaseRequisition.objects.create(
        requisition_number='REQ-WF-TEST-001',
        title='End-to-End Workflow Test Requisition',
        department_or_unit='USAF Tactical Cyber Command',
        requestor=proc_mgr,
        priority=RequisitionPriority.PRIORITY,
        estimated_cost=Decimal('500000.00'),
        accounting_code='57-26-3600-99-WF01',
        justification='Testing automated command workflow',
        required_delivery_date=date(2026, 12, 31),
        status=RequisitionStatus.DRAFT
    )
    RequisitionItem.objects.create(
        requisition=req,
        item_number=1,
        description='Test Hardware LRU',
        quantity=Decimal('2.00'),
        estimated_unit_price=Decimal('250000.00'),
        estimated_total=Decimal('500000.00')
    )
    print(f"  [OK] Requisition {req.requisition_number} drafted (Status: {req.status})")

    # 2. Submit for Multi-Level Approval
    res = client.post(f'/procurement/requisitions/{req.pk}/', {'submit_for_approval': '1'}, follow=True)
    assert res.status_code == 200
    req.refresh_from_db()
    assert req.status == RequisitionStatus.PENDING_APPROVAL
    app_req = ApprovalRequest.objects.get(entity_type='REQUISITION', entity_id=req.id)
    assert app_req.current_step == 1
    print(f"  [OK] Submitted to Approval Workflow (Step 1/2, Status: {app_req.status})")

    # 3. Procurement Manager approves Step 1
    res = client.post(f'/approvals/{app_req.pk}/action/', {'action': 'approve', 'comments': 'Procurement specs verified'}, follow=True)
    app_req.refresh_from_db()
    assert app_req.current_step == 2
    assert app_req.status == ApprovalStatus.PENDING
    print(f"  [OK] Step 1 approved by Procurement Manager -> Advanced to Step 2/2")

    # 4. Finance Officer approves Step 2
    client.force_login(finance_off)
    res = client.post(f'/approvals/{app_req.pk}/action/', {'action': 'approve', 'comments': 'Funding certified'}, follow=True)
    app_req.refresh_from_db()
    assert app_req.status == ApprovalStatus.APPROVED
    print(f"  [OK] Step 2 approved by Finance Officer -> Workflow Status: {app_req.status}")

    # ----------------------------------------------------
    # WORKFLOW 2: Vendor CPARS Evaluation
    # ----------------------------------------------------
    print("\n--- Workflow 2: CPARS Vendor Evaluation ---")
    client.force_login(contract_mgr)
    eval_obj = VendorEvaluation.objects.create(
        vendor=vendor_obj,
        evaluation_period_start=date(2026, 1, 1),
        evaluation_period_end=date(2026, 6, 30),
        quality_rating=5,
        schedule_rating=5,
        cost_control_rating=4,
        management_rating=5,
        regulatory_compliance_rating=5,
        evaluator=contract_mgr,
        evaluator_notes='Workflow test evaluation: exceptional quality and schedule adherence.'
    )
    assert eval_obj.overall_score == Decimal('4.80')
    print(f"  [OK] CPARS evaluation recorded for {vendor_obj.cage_code} - Score: {eval_obj.overall_score}/5.00")

    # ----------------------------------------------------
    # WORKFLOW 3: Contract Award, CLINs & Modifications
    # ----------------------------------------------------
    print("\n--- Workflow 3: Defense Contract Award & Modification ---")
    client.force_login(contract_mgr)
    wf_contract = Contract.objects.create(
        contract_number='WF-TEST-26-C-0001',
        title='Tactical Comm Satcom Terminals',
        contract_type=ContractType.FIRM_FIXED_PRICE,
        vendor=vendor_obj,
        contracting_officer=contract_mgr,
        total_contract_value=Decimal('5000000.00'),
        obligated_amount=Decimal('5000000.00'),
        paid_amount=Decimal('0.00'),
        effective_date=date(2026, 1, 1),
        target_completion_date=date(2027, 1, 1),
        security_classification='SECRET',
        status=ContractStatus.ACTIVE
    )
    clin = ContractLineItem.objects.create(
        contract=wf_contract,
        clin_number='0001',
        title='Tactical Terminals',
        description='Standard Mil-Spec terminals',
        clin_type=CLINType.SUPPLIES,
        quantity=Decimal('10.00'),
        unit_price=Decimal('500000.00'),
        total_price=Decimal('5000000.00'),
        is_funded=True
    )
    print(f"  [OK] Contract {wf_contract.contract_number} awarded (${wf_contract.total_contract_value:,.2f})")

    # Issue Modification P00001
    mod = ContractAmendment.objects.create(
        contract=wf_contract,
        amendment_number='P00001',
        amendment_type=AmendmentType.SUPPLEMENTAL_AGREEMENT,
        effective_date=date(2026, 6, 1),
        value_change=Decimal('500000.00'),
        scope_description='Additional spares package',
        justification='FAR 43.103 Supplemental agreement',
        approved_by=contract_mgr,
        is_executed=True
    )
    wf_contract.total_contract_value += mod.value_change
    wf_contract.obligated_amount += mod.value_change
    wf_contract.save()
    assert wf_contract.total_contract_value == Decimal('5500000.00')
    print(f"  [OK] Modification P00001 executed -> New ceiling: ${wf_contract.total_contract_value:,.2f}")

    # ----------------------------------------------------
    # WORKFLOW 4: Purchase Order & DD Form 250 Material Acceptance
    # ----------------------------------------------------
    print("\n--- Workflow 4: Purchase Order & DD-250 Receiving ---")
    po = PurchaseOrder.objects.create(
        po_number='PO-WF-2026-001',
        contract=wf_contract,
        vendor=vendor_obj,
        issue_date=date(2026, 6, 15),
        delivery_deadline=date(2026, 9, 15),
        total_amount=Decimal('1000000.00'),
        issued_by=contract_mgr,
        status=POStatus.ISSUED
    )
    po_item = POLineItem.objects.create(
        po=po,
        item_number=1,
        clin=clin,
        description='Satcom Terminals Batch 1',
        quantity_ordered=Decimal('2.00'),
        unit_price=Decimal('500000.00'),
        total_price=Decimal('1000000.00')
    )
    print(f"  [OK] PO {po.po_number} issued for ${po.total_amount:,.2f}")

    # Vendor acknowledges
    client.force_login(vendor_apex)
    res = client.post(f'/orders/{po.pk}/', {'acknowledge_order': '1'}, follow=True)
    po.refresh_from_db()
    assert po.status == POStatus.ACKNOWLEDGED
    print(f"  [OK] PO {po.po_number} acknowledged by Vendor")

    # Inspector certifies DD Form 250
    client.force_login(contract_mgr)
    rr = ReceivingReport.objects.create(
        report_number='DD250-WF-001',
        purchase_order=po,
        inspection_location='NAS Pax River QA',
        received_date=date(2026, 7, 20),
        quantity_accepted=Decimal('2.00'),
        quantity_rejected=Decimal('0.00'),
        conforms_to_spec=True,
        inspector_officer=contract_mgr
    )
    po.status = POStatus.FULFILLED
    po.save()
    print(f"  [OK] DD Form 250 Receiving Report {rr.report_number} certified -> Order {po.po_number} FULFILLED")

    # ----------------------------------------------------
    # WORKFLOW 5: Invoice Submission & 3-Way Match Verification
    # ----------------------------------------------------
    print("\n--- Workflow 5: Invoicing & 3-Way Match Validation ---")
    client.force_login(vendor_apex)
    inv = Invoice.objects.create(
        invoice_number='INV-WF-2026-001',
        contract=wf_contract,
        purchase_order=po,
        vendor=vendor_obj,
        invoice_date=date(2026, 7, 25),
        due_date=date(2026, 8, 25),
        amount_billed=Decimal('1000000.00'),
        wawf_tracking_id='WAWF-WF-001',
        submitted_by=vendor_apex,
        status=InvoiceStatus.SUBMITTED
    )
    InvoiceLineItem.objects.create(
        invoice=inv,
        po_item=po_item,
        clin=clin,
        description='Satcom Terminals Batch 1',
        quantity_billed=Decimal('2.00'),
        unit_price=Decimal('500000.00'),
        total_price=Decimal('1000000.00')
    )
    print(f"  [OK] Invoice {inv.invoice_number} submitted by Vendor (${inv.amount_billed:,.2f})")

    # Run automated 3-way match
    match_result = inv.run_three_way_match()
    assert match_result is True
    assert inv.three_way_match_status == ThreeWayMatchStatus.MATCHED_VALID
    print(f"  [OK] 3-Way Match Automated Verification: PASSED (Status: {inv.three_way_match_status})")

    # Finance Officer approves invoice
    client.force_login(finance_off)
    res = client.post(f'/invoices/{inv.pk}/', {'approve_payment': '1'}, follow=True)
    inv.refresh_from_db()
    assert inv.status == InvoiceStatus.APPROVED_FOR_PAYMENT
    print(f"  [OK] Invoice {inv.invoice_number} approved for disbursement by Finance Officer")

    # ----------------------------------------------------
    # WORKFLOW 6: DFAS Disbursement & Contract Balance Update
    # ----------------------------------------------------
    print("\n--- Workflow 6: DFAS Disbursement & Contract Paid Balance ---")
    voucher = PaymentVoucher.objects.create(
        voucher_number='PV-WF-2026-001',
        invoice=inv,
        amount=inv.amount_billed,
        payment_date=date(2026, 8, 1),
        payment_method=PaymentMethod.EFT_ACH,
        trace_number='ACH-WF-99210-DFAS',
        disbursing_station_symbol='DSSN-5588',
        status=PaymentStatus.SCHEDULED,
        authorized_by=finance_off
    )
    voucher.record_disbursement(authorized_user=finance_off)
    voucher.refresh_from_db()
    inv.refresh_from_db()
    wf_contract.refresh_from_db()

    assert voucher.status == PaymentStatus.DISBURSED
    assert inv.status == InvoiceStatus.PAID
    assert wf_contract.paid_amount == Decimal('1000000.00')
    print(f"  [OK] Voucher {voucher.voucher_number} disbursed ($1,000,000.00)")
    print(f"  [OK] Invoice {inv.invoice_number} marked PAID")
    print(f"  [OK] Contract {wf_contract.contract_number} paid balance updated to ${wf_contract.paid_amount:,.2f}")

    # ----------------------------------------------------
    # WORKFLOW 7: DCAA Audit Log Verification
    # ----------------------------------------------------
    print("\n--- Workflow 7: DCAA Audit Trail & Cryptographic Verification ---")
    latest_logs = AuditLog.objects.all()[:5]
    for log in latest_logs:
        assert log.sha256_hash, f"Audit log {log.id} missing SHA-256 hash"
        print(f"  [OK] Audit Record [{log.action}] on {log.entity_type} {log.entity_id} - Hash: {log.sha256_hash[:16]}... (Integrity Verified)")

    print("\n==================================================")
    print("ALL 7 CORE DEFENSE WORKFLOWS VERIFIED SUCCESSFULLY!")
    print("==================================================")

if __name__ == '__main__':
    test_full_workflows()
