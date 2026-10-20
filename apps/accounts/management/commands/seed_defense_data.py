from decimal import Decimal
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model

from apps.accounts.models import UserRole, SecurityClearance
from apps.vendors.models import Vendor, VendorEvaluation, VendorDocument, VendorStatus, BusinessType, CMMCOverallLevel
from apps.procurement.models import (
    ProcurementPlan, PurchaseRequisition, RequisitionItem, Solicitation, BidProposal,
    PlanStatus, RequisitionPriority, RequisitionStatus, SolicitationType, SetAsideType, SolicitationStatus
)
from apps.contracts.models import (
    Contract, ContractLineItem, ContractAmendment, ContractMilestone,
    ContractType, ContractStatus, CLINType, AmendmentType, MilestoneStatus
)
from apps.orders.models import PurchaseOrder, POLineItem, ReceivingReport, POStatus, FOBPoint
from apps.invoices.models import Invoice, InvoiceLineItem, InvoiceStatus, ThreeWayMatchStatus
from apps.payments.models import PaymentVoucher, BudgetLedger, PaymentMethod, PaymentStatus
from apps.approvals.models import ApprovalRequest, ApprovalStep, ApprovalStatus, ApprovalEntityType, UrgencyLevel
from apps.notifications.models import Notification, NotificationLevel
from apps.audit.models import AuditLog, AuditAction

User = get_user_model()


class Command(BaseCommand):
    help = 'Seeds realistic synthetic demo defense procurement and contract data'

    def handle(self, *args, **options):
        self.stdout.write("Starting Defense Data Seeding...")

        # 1. Defense Vendors
        vendors_data = [
            {
                'legal_name': 'Apex Defense Systems Inc.',
                'dba_name': 'Apex Defense',
                'cage_code': '1A2B3',
                'uei': 'APEX9911X402',
                'duns_number': '089456123',
                'tax_id': '12-3456789',
                'business_type': BusinessType.LARGE_PRIME,
                'facility_clearance': 'SECRET',
                'cmmc_level': CMMCOverallLevel.LEVEL_2,
                'is_itar_registered': True,
                'naics_codes': '336411, 541330, 541715',
                'primary_contact_name': 'Marcus Vance',
                'primary_contact_email': 'm.vance@apexdefense.synth',
                'primary_contact_phone': '+1-703-555-0142',
                'address_line1': '1500 Crystal Drive, Suite 800',
                'city': 'Arlington',
                'state': 'VA',
                'postal_code': '22202',
                'capabilities_statement': 'Tier-1 defense prime specializing in advanced airborne radar arrays, electronic countermeasure pods, and avionics mission computers.',
                'status': VendorStatus.ACTIVE_CLEARED
            },
            {
                'legal_name': 'Sentinel Aerospace Corporation',
                'dba_name': 'Sentinel Aero',
                'cage_code': '4K8M9',
                'uei': 'SENT8822B710',
                'duns_number': '098123765',
                'tax_id': '23-4567890',
                'business_type': BusinessType.LARGE_PRIME,
                'facility_clearance': 'TOP_SECRET',
                'cmmc_level': CMMCOverallLevel.LEVEL_3,
                'is_itar_registered': True,
                'naics_codes': '336411, 334511, 541715',
                'primary_contact_name': 'Elena Rostova',
                'primary_contact_email': 'e.rostova@sentinelaero.synth',
                'primary_contact_phone': '+1-817-555-0199',
                'address_line1': '4200 Lockheed Boulevard',
                'city': 'Fort Worth',
                'state': 'TX',
                'postal_code': '76108',
                'capabilities_statement': 'Aerospace structures, stealth skin composite manufacturing, F-35 weapon bay actuation, and flight control software systems.',
                'status': VendorStatus.ACTIVE_CLEARED
            },
            {
                'legal_name': 'Aegis Cyber Defense Technologies',
                'dba_name': 'Aegis Cyber',
                'cage_code': '7R2P1',
                'uei': 'AEGIS7733C12',
                'duns_number': '112233445',
                'tax_id': '34-5678901',
                'business_type': BusinessType.SDVOSB,
                'facility_clearance': 'SECRET',
                'cmmc_level': CMMCOverallLevel.LEVEL_2,
                'is_itar_registered': True,
                'naics_codes': '541512, 541519, 541715',
                'primary_contact_name': 'Cmdr. James Hall (Ret.)',
                'primary_contact_email': 'j.hall@aegiscyber.synth',
                'primary_contact_phone': '+1-301-555-0182',
                'address_line1': '8900 Cyber Way, Suite 300',
                'city': 'Columbia',
                'state': 'MD',
                'postal_code': '21045',
                'capabilities_statement': 'Zero-trust architecture for DoD weapons platforms, tactical software assurance, hardware cryptographic tamper-resistance, and red-teaming.',
                'status': VendorStatus.ACTIVE_CLEARED
            },
            {
                'legal_name': 'Cerberus Tactical Logistics Group',
                'dba_name': 'Cerberus Logistics',
                'cage_code': '9W3D4',
                'uei': 'CERB6644D88',
                'duns_number': '223344556',
                'tax_id': '45-6789012',
                'business_type': BusinessType.VOSB,
                'facility_clearance': 'CONFIDENTIAL',
                'cmmc_level': CMMCOverallLevel.LEVEL_1,
                'is_itar_registered': True,
                'naics_codes': '488190, 541614',
                'primary_contact_name': 'Robert Hayes',
                'primary_contact_email': 'r.hayes@cerberustac.synth',
                'primary_contact_phone': '+1-910-555-0123',
                'address_line1': '120 Bragg Commerce Park',
                'city': 'Fayetteville',
                'state': 'NC',
                'postal_code': '28303',
                'capabilities_statement': 'Expeditionary warehousing, packaging per MIL-STD-2073, rapid field spares distribution, and global tactical sealift staging.',
                'status': VendorStatus.ACTIVE_CLEARED
            },
            {
                'legal_name': 'Valkyrie Unmanned Systems LLC',
                'dba_name': 'Valkyrie Drones',
                'cage_code': '3X5T7',
                'uei': 'VALK5555E33',
                'duns_number': '334455667',
                'tax_id': '56-7890123',
                'business_type': BusinessType.SDB_8A,
                'facility_clearance': 'SECRET',
                'cmmc_level': CMMCOverallLevel.LEVEL_2,
                'is_itar_registered': True,
                'naics_codes': '336411, 541715',
                'primary_contact_name': 'Dr. Tara Chen',
                'primary_contact_email': 't.chen@valkyrieuas.synth',
                'primary_contact_phone': '+1-858-555-0177',
                'address_line1': '9300 Torrey Pines Road',
                'city': 'San Diego',
                'state': 'CA',
                'postal_code': '92037',
                'capabilities_statement': 'Autonomous swarming unmanned aerial vehicles (UAVs), attritable airframes, AI edge navigation in GPS-denied environments.',
                'status': VendorStatus.ACTIVE_CLEARED
            }
        ]

        created_vendors = {}
        for vd in vendors_data:
            v, _ = Vendor.objects.update_or_create(cage_code=vd['cage_code'], defaults=vd)
            created_vendors[v.cage_code] = v

        # 2. Defense User Accounts
        default_pwd = 'DefenseSecure2026!'
        users_config = [
            {
                'username': 'admin',
                'email': 'admin@defensecommand.synth',
                'first_name': 'Alexander',
                'last_name': 'Sterling',
                'role': UserRole.ADMIN,
                'rank_or_title': 'SES / Chief Technology Officer',
                'clearance_level': SecurityClearance.TOP_SECRET_SCI,
                'agency_or_branch': 'Defense Logistics Agency (DLA HQ)',
                'badge_number': 'DOD-CAC-00101',
                'is_superuser': True,
                'is_staff': True,
            },
            {
                'username': 'proc_mgr',
                'email': 'proc.manager@afmc.synth',
                'first_name': 'Marcus',
                'last_name': 'Briggs',
                'role': UserRole.PROCUREMENT_MANAGER,
                'rank_or_title': 'GS-15 Acquisition Director',
                'clearance_level': SecurityClearance.SECRET,
                'agency_or_branch': 'Air Force Materiel Command (AFMC)',
                'badge_number': 'DOD-CAC-08421',
                'is_staff': True,
            },
            {
                'username': 'contract_mgr',
                'email': 'contract.officer@navair.synth',
                'first_name': 'Sarah',
                'last_name': 'Jenkins',
                'role': UserRole.CONTRACT_MANAGER,
                'rank_or_title': 'GS-14 Warranted Contracting Officer',
                'clearance_level': SecurityClearance.SECRET,
                'agency_or_branch': 'Naval Air Systems Command (NAVAIR)',
                'badge_number': 'DOD-CAC-11983',
                'is_staff': True,
            },
            {
                'username': 'finance_off',
                'email': 'comptroller@dfas.synth',
                'first_name': 'David',
                'last_name': 'Chen',
                'role': UserRole.FINANCE_OFFICER,
                'rank_or_title': 'GS-14 Comptroller / DFAS Officer',
                'clearance_level': SecurityClearance.SECRET,
                'agency_or_branch': 'Defense Finance and Accounting Service (DFAS)',
                'badge_number': 'DOD-CAC-44210',
                'is_staff': True,
            },
            {
                'username': 'auditor',
                'email': 'dcaa.auditor@dcaa.synth',
                'first_name': 'Rachel',
                'last_name': 'Monroe',
                'role': UserRole.AUDITOR,
                'rank_or_title': 'Senior DCAA Forensic Auditor',
                'clearance_level': SecurityClearance.SECRET,
                'agency_or_branch': 'Defense Contract Audit Agency (DCAA)',
                'badge_number': 'DOD-CAC-77619',
                'is_staff': True,
            },
            {
                'username': 'vendor_apex',
                'email': 'm.vance@apexdefense.synth',
                'first_name': 'Marcus',
                'last_name': 'Vance',
                'role': UserRole.VENDOR,
                'rank_or_title': 'VP Government Systems',
                'clearance_level': SecurityClearance.SECRET,
                'agency_or_branch': 'Apex Defense Systems Inc.',
                'vendor': created_vendors['1A2B3'],
                'badge_number': 'DEF-IND-11029',
                'is_staff': False,
            },
            {
                'username': 'vendor_sentinel',
                'email': 'e.rostova@sentinelaero.synth',
                'first_name': 'Elena',
                'last_name': 'Rostova',
                'role': UserRole.VENDOR,
                'rank_or_title': 'Director Defense Contracts',
                'clearance_level': SecurityClearance.TOP_SECRET,
                'agency_or_branch': 'Sentinel Aerospace Corporation',
                'vendor': created_vendors['4K8M9'],
                'badge_number': 'DEF-IND-22941',
                'is_staff': False,
            }
        ]

        created_users = {}
        for uc in users_config:
            u, created = User.objects.update_or_create(
                username=uc['username'],
                defaults={
                    'email': uc['email'],
                    'first_name': uc['first_name'],
                    'last_name': uc['last_name'],
                    'role': uc['role'],
                    'rank_or_title': uc['rank_or_title'],
                    'clearance_level': uc['clearance_level'],
                    'agency_or_branch': uc['agency_or_branch'],
                    'vendor': uc.get('vendor'),
                    'badge_number': uc.get('badge_number', ''),
                    'is_superuser': uc.get('is_superuser', False),
                    'is_staff': uc.get('is_staff', False),
                }
            )
            u.set_password(default_pwd)
            u.save()
            created_users[u.username] = u

        # 3. Budget Ledger
        ledger_entries = [
            {
                'fiscal_year': 2026,
                'account_code': 'AF-3600-RDTE-CYBER',
                'title': 'Air Force Research, Development, Test & Evaluation (RDT&E) — Cyber & Tactical Sensors',
                'agency_component': 'Department of the Air Force',
                'total_appropriation': Decimal('450000000.00'),
                'committed_amount': Decimal('320000000.00'),
                'obligated_amount': Decimal('285000000.00'),
                'disbursed_amount': Decimal('142000000.00')
            },
            {
                'fiscal_year': 2026,
                'account_code': 'NAV-1506-APN-F35',
                'title': 'Navy Aircraft Procurement (APN) — Tactical Avionics & Carrier Integration',
                'agency_component': 'Department of the Navy',
                'total_appropriation': Decimal('620000000.00'),
                'committed_amount': Decimal('490000000.00'),
                'obligated_amount': Decimal('430000000.00'),
                'disbursed_amount': Decimal('260000000.00')
            },
            {
                'fiscal_year': 2026,
                'account_code': 'ACC-2035-OPA-UAS',
                'title': 'Army Other Procurement (OPA) — Tactical Unmanned Aerial Reconnaissance Fleet',
                'agency_component': 'Department of the Army',
                'total_appropriation': Decimal('180000000.00'),
                'committed_amount': Decimal('115000000.00'),
                'obligated_amount': Decimal('98000000.00'),
                'disbursed_amount': Decimal('45000000.00')
            },
            {
                'fiscal_year': 2026,
                'account_code': 'DLA-0100-OM-LOGISTICS',
                'title': 'Defense-Wide Operations & Maintenance — DLA Strategic Hardware Distribution',
                'agency_component': 'Defense Logistics Agency',
                'total_appropriation': Decimal('95000000.00'),
                'committed_amount': Decimal('72000000.00'),
                'obligated_amount': Decimal('68000000.00'),
                'disbursed_amount': Decimal('52000000.00')
            }
        ]
        for le in ledger_entries:
            BudgetLedger.objects.update_or_create(account_code=le['account_code'], defaults=le)

        # 4. Procurement Plans
        plan_af, _ = ProcurementPlan.objects.update_or_create(
            plan_number='PP-FY26-AFMC-001',
            defaults={
                'title': 'Air Force Tactical Sensors & Avionics Modernization Plan',
                'fiscal_year': 2026,
                'agency_branch': 'Air Force Materiel Command (AFMC)',
                'estimated_budget': Decimal('45000000.00'),
                'approved_budget': Decimal('42000000.00'),
                'strategy_summary': 'Acquisition strategy leveraging competitive RFP under FAR Part 15 for modular open systems architecture (MOSA) sensor packages.',
                'target_quarter': 'Q1',
                'status': PlanStatus.APPROVED,
                'created_by': created_users['proc_mgr']
            }
        )

        # 5. Purchase Requisitions
        req1, _ = PurchaseRequisition.objects.update_or_create(
            requisition_number='REQ-2026-0412',
            defaults={
                'plan': plan_af,
                'title': 'Next-Gen Active Electronically Scanned Array (AESA) Radar Transceivers',
                'department_or_unit': 'Air Force Research Laboratory / Sensors Directorate',
                'requestor': created_users['proc_mgr'],
                'priority': RequisitionPriority.PRIORITY,
                'estimated_cost': Decimal('14500000.00'),
                'accounting_code': '57-26-3600-25-1104',
                'justification': 'Immediate mission requirement for high-altitude strike fighter radar upgrade to maintain air dominance in high-clutter contested environments.',
                'required_delivery_date': date(2026, 12, 15),
                'status': RequisitionStatus.APPROVED
            }
        )
        RequisitionItem.objects.update_or_create(
            requisition=req1, item_number=1,
            defaults={
                'part_number': '5840-01-689-1102',
                'description': 'AESA Gallium Nitride (GaN) Transceiver Front-End Module',
                'quantity': Decimal('20.00'),
                'unit_of_measure': 'EA',
                'estimated_unit_price': Decimal('500000.00'),
                'estimated_total': Decimal('10000000.00')
            }
        )
        RequisitionItem.objects.update_or_create(
            requisition=req1, item_number=2,
            defaults={
                'part_number': '7021-01-645-8899',
                'description': 'Tactical High-Performance Mission Processor & Radar Signal Controller',
                'quantity': Decimal('15.00'),
                'unit_of_measure': 'EA',
                'estimated_unit_price': Decimal('300000.00'),
                'estimated_total': Decimal('4500000.00')
            }
        )

        req_urgent, _ = PurchaseRequisition.objects.update_or_create(
            requisition_number='REQ-2026-0988',
            defaults={
                'plan': plan_af,
                'title': 'Immediate Counter-UAS Jamming Frequency Synthesizers',
                'department_or_unit': 'CENTCOM Tactical Operations Group / Air Base Defense',
                'requestor': created_users['proc_mgr'],
                'priority': RequisitionPriority.URGENT_OPERATIONAL_NEED,
                'estimated_cost': Decimal('3800000.00'),
                'accounting_code': '57-26-3600-44-9912',
                'justification': 'Combat Joint Urgent Operational Need (JUON) to counter hostile drone swarms targeting forward staging airfield installations.',
                'required_delivery_date': date(2026, 11, 1),
                'status': RequisitionStatus.PENDING_APPROVAL
            }
        )

        # 6. Solicitations & Proposals
        solicitation, _ = Solicitation.objects.update_or_create(
            solicitation_number='FA8650-26-R-1002',
            defaults={
                'requisition': req1,
                'title': 'Next-Gen Airborne Tactical Radar Architecture (NATRA)',
                'solicitation_type': SolicitationType.RFP,
                'set_aside_type': SetAsideType.FULL_AND_OPEN,
                'classification_required': 'SECRET',
                'naics_code': '336411',
                'issue_date': date(2026, 1, 10),
                'closing_date': timezone.now() + timedelta(days=30),
                'statement_of_work': 'The contractor shall design, fabricate, flight-test, and deliver twenty (20) operational Active Electronically Scanned Array (AESA) radar receiver/transmitter line-replaceable units conforming to MIL-STD-810H and MIL-STD-461G standards.',
                'evaluation_criteria': 'Source selection will be conducted in accordance with FAR Part 15 Best Value Tradeoff process. Evaluation factors: 1. Technical Capability and MOSA conformance (Highest Importance); 2. Past Performance (CAGE CPARS history); 3. Total Evaluated Price.',
                'contracting_officer': created_users['contract_mgr'],
                'status': SolicitationStatus.PUBLISHED
            }
        )

        # 7. Defense Contracts
        contracts_data = [
            {
                'contract_number': 'FA8650-26-C-1042',
                'title': 'Next-Gen Tactical Radar Integration (NATRA)',
                'contract_type': ContractType.FIRM_FIXED_PRICE,
                'vendor': created_vendors['1A2B3'], # Apex Defense
                'solicitation': solicitation,
                'requisition': req1,
                'contracting_officer': created_users['contract_mgr'],
                'program_manager': created_users['proc_mgr'],
                'security_classification': 'SECRET',
                'total_contract_value': Decimal('14500000.00'),
                'obligated_amount': Decimal('9500000.00'),
                'invoiced_amount': Decimal('5200000.00'),
                'paid_amount': Decimal('5200000.00'),
                'effective_date': date(2026, 2, 1),
                'target_completion_date': date(2027, 2, 1),
                'status': ContractStatus.ACTIVE,
                'special_provisions': 'DFARS 252.204-7012 (Safeguarding Covered Defense Information)\nNIST SP 800-171 Rev 2 Compliance Mandatory\nSpecialty Metals Restriction (DFARS 252.225-7009)'
            },
            {
                'contract_number': 'N00019-26-C-0089',
                'title': 'F-35 Avionics Cyber Defense Suite',
                'contract_type': ContractType.COST_PLUS_FIXED_FEE,
                'vendor': created_vendors['4K8M9'], # Sentinel Aerospace
                'contracting_officer': created_users['contract_mgr'],
                'program_manager': created_users['proc_mgr'],
                'security_classification': 'TOP_SECRET',
                'total_contract_value': Decimal('28200000.00'),
                'obligated_amount': Decimal('18000000.00'),
                'invoiced_amount': Decimal('12500000.00'),
                'paid_amount': Decimal('12500000.00'),
                'effective_date': date(2026, 1, 15),
                'target_completion_date': date(2027, 6, 30),
                'status': ContractStatus.ACTIVE,
                'special_provisions': 'ITAR 22 CFR 120-130\nDoD Instruction 5200.48 Controlled Unclassified Information\nTop Secret Facility Clearance FCL Enforced'
            },
            {
                'contract_number': 'W911QX-26-C-0034',
                'title': 'Autonomous Reconnaissance Drone Fleet',
                'contract_type': ContractType.IDIQ,
                'vendor': created_vendors['3X5T7'], # Valkyrie Drones
                'contracting_officer': created_users['contract_mgr'],
                'program_manager': created_users['proc_mgr'],
                'security_classification': 'SECRET',
                'total_contract_value': Decimal('8750000.00'),
                'obligated_amount': Decimal('6000000.00'),
                'invoiced_amount': Decimal('3100000.00'),
                'paid_amount': Decimal('3100000.00'),
                'effective_date': date(2026, 3, 1),
                'target_completion_date': date(2027, 3, 1),
                'status': ContractStatus.ACTIVE,
                'special_provisions': 'FAR 52.204-21 Basic Safeguarding\nSection 889 Telecommunications Prohibition'
            }
        ]

        created_contracts = {}
        for cd in contracts_data:
            c, _ = Contract.objects.update_or_create(contract_number=cd['contract_number'], defaults=cd)
            created_contracts[c.contract_number] = c

        # CLINs for primary contract
        c_apex = created_contracts['FA8650-26-C-1042']
        ContractLineItem.objects.update_or_create(
            contract=c_apex, clin_number='0001',
            defaults={
                'title': 'AESA GaN Transceiver Hardware Subsystems',
                'description': 'Flight-certified transceiver line-replaceable units with embedded GaN modules.',
                'clin_type': CLINType.SUPPLIES,
                'quantity': Decimal('10.00'),
                'unit_of_measure': 'EA',
                'unit_price': Decimal('500000.00'),
                'total_price': Decimal('5000000.00'),
                'funding_code': 'ACRN-AA',
                'is_funded': True
            }
        )
        ContractLineItem.objects.update_or_create(
            contract=c_apex, clin_number='0002',
            defaults={
                'title': 'Flight Software Integration & Radar Algorithmic Processing',
                'description': 'Real-time firmware algorithms, target tracking libraries, and MOSA interfaces.',
                'clin_type': CLINType.SERVICES,
                'quantity': Decimal('1.00'),
                'unit_of_measure': 'LOT',
                'unit_price': Decimal('4500000.00'),
                'total_price': Decimal('4500000.00'),
                'funding_code': 'ACRN-AB',
                'is_funded': True
            }
        )
        ContractLineItem.objects.update_or_create(
            contract=c_apex, clin_number='0003',
            defaults={
                'title': 'Contract Data Requirements List (CDRL Data Package)',
                'description': 'Technical data package, EMI test reports, safety verification matrices.',
                'clin_type': CLINType.DATA_CDRL,
                'quantity': Decimal('1.00'),
                'unit_of_measure': 'LOT',
                'unit_price': Decimal('0.00'),
                'total_price': Decimal('0.00'),
                'funding_code': 'NSP',
                'is_funded': True
            }
        )

        # Contract Modifications (Amendments)
        ContractAmendment.objects.update_or_create(
            contract=c_apex, amendment_number='P00001',
            defaults={
                'amendment_type': AmendmentType.SUPPLEMENTAL_AGREEMENT,
                'effective_date': date(2026, 4, 1),
                'value_change': Decimal('1500000.00'),
                'scope_description': 'Exercise Option CLIN 0004 for additional 3 test articles and enhanced electronic warfare spectrum testing.',
                'justification': 'Authority: FAR 43.103(a) Bilateral agreement under operational requirements expansion.',
                'approved_by': created_users['contract_mgr'],
                'is_executed': True
            }
        )

        # Contract Milestones
        ContractMilestone.objects.update_or_create(
            contract=c_apex, milestone_code='MS-PDR-01',
            defaults={
                'title': 'Preliminary Design Review (PDR)',
                'due_date': date(2026, 3, 15),
                'deliverable_description': 'PDR technical data package, thermal modeling analysis, and interface design.',
                'associated_value': Decimal('1000000.00'),
                'status': MilestoneStatus.ACCEPTED,
                'acceptance_date': date(2026, 3, 20),
                'accepted_by': created_users['contract_mgr']
            }
        )
        ContractMilestone.objects.update_or_create(
            contract=c_apex, milestone_code='MS-CDR-02',
            defaults={
                'title': 'Critical Design Review (CDR)',
                'due_date': date(2026, 8, 10),
                'deliverable_description': 'Full schematic release, embedded software build 2.0, environmental qualification test plan.',
                'associated_value': Decimal('2000000.00'),
                'status': MilestoneStatus.ACCEPTED,
                'acceptance_date': date(2026, 8, 15),
                'accepted_by': created_users['contract_mgr']
            }
        )

        # 8. Purchase Orders & DD-250 Receiving
        po1, _ = PurchaseOrder.objects.update_or_create(
            po_number='PO-2026-0108',
            defaults={
                'contract': c_apex,
                'vendor': created_vendors['1A2B3'],
                'issue_date': date(2026, 3, 1),
                'delivery_deadline': date(2026, 6, 1),
                'fob_point': FOBPoint.DESTINATION,
                'shipping_address': 'DLA Depot, Bldg 400, New Cumberland, PA 17070',
                'billing_address': 'DFAS Columbus Center, Columbus, OH 43213',
                'total_amount': Decimal('2500000.00'),
                'issued_by': created_users['contract_mgr'],
                'status': POStatus.FULFILLED
            }
        )
        po1_item, _ = POLineItem.objects.update_or_create(
            po=po1, item_number=1,
            defaults={
                'description': 'Initial Delivery Lot 1: GaN AESA Transceiver Modules (5 EA)',
                'quantity_ordered': Decimal('5.00'),
                'quantity_received': Decimal('5.00'),
                'unit_price': Decimal('500000.00'),
                'total_price': Decimal('2500000.00')
            }
        )

        ReceivingReport.objects.update_or_create(
            report_number='DD250-2026-0089',
            defaults={
                'purchase_order': po1,
                'inspection_location': 'Naval Air Station Patuxent River, MD — QA Hangar 4',
                'received_date': date(2026, 5, 28),
                'quantity_accepted': Decimal('5.00'),
                'quantity_rejected': Decimal('0.00'),
                'conforms_to_spec': True,
                'inspector_officer': created_users['contract_mgr'],
                'dd_form_250_certified': True,
                'notes': 'All 5 units underwent RF power output inspection and environmental seal check. Zero defects noted.'
            }
        )

        # 9. Invoices (1 Matched & Paid, 1 Matched & Ready for payment, 1 Flagged with Variance!)
        # Invoice 1: Fully Matched & Paid
        inv1, _ = Invoice.objects.update_or_create(
            invoice_number='INV-2026-0041',
            defaults={
                'contract': c_apex,
                'purchase_order': po1,
                'vendor': created_vendors['1A2B3'],
                'invoice_date': date(2026, 6, 5),
                'due_date': date(2026, 7, 5),
                'amount_billed': Decimal('2500000.00'),
                'three_way_match_status': ThreeWayMatchStatus.MATCHED_VALID,
                'variance_amount': Decimal('0.00'),
                'variance_details': '3-Way Match Verified: Contract FA8650-26-C-1042, PO-2026-0108, and DD250-2026-0089 matched.',
                'status': InvoiceStatus.PAID,
                'wawf_tracking_id': 'WAWF-2026-88102',
                'submitted_by': created_users['vendor_apex'],
                'approved_by': created_users['finance_off']
            }
        )
        InvoiceLineItem.objects.update_or_create(
            invoice=inv1,
            defaults={
                'description': 'GaN AESA Transceiver Units Lot 1',
                'quantity_billed': Decimal('5.00'),
                'unit_price': Decimal('500000.00'),
                'total_price': Decimal('2500000.00')
            }
        )

        # Payment voucher for invoice 1
        PaymentVoucher.objects.update_or_create(
            voucher_number='PV-2026-0319',
            defaults={
                'invoice': inv1,
                'amount': Decimal('2500000.00'),
                'payment_date': date(2026, 6, 25),
                'payment_method': PaymentMethod.EFT_ACH,
                'trace_number': 'ACH-20260625-DFAS-99120',
                'disbursing_station_symbol': 'DSSN-5588',
                'status': PaymentStatus.DISBURSED,
                'authorized_by': created_users['finance_off'],
                'notes': 'Prompt payment within 20 days. Net 30 standard compliance.'
            }
        )

        # Invoice 2: 3-Way Matched and Approved, ready for payment voucher creation
        inv2, _ = Invoice.objects.update_or_create(
            invoice_number='INV-2026-0092',
            defaults={
                'contract': c_apex,
                'purchase_order': po1,
                'vendor': created_vendors['1A2B3'],
                'invoice_date': date(2026, 9, 1),
                'due_date': date(2026, 10, 1),
                'amount_billed': Decimal('1200000.00'),
                'three_way_match_status': ThreeWayMatchStatus.MATCHED_VALID,
                'variance_amount': Decimal('0.00'),
                'variance_details': 'Reconciliation verified against CLIN 0002 services milestone.',
                'status': InvoiceStatus.APPROVED_FOR_PAYMENT,
                'wawf_tracking_id': 'WAWF-2026-91402',
                'submitted_by': created_users['vendor_apex'],
                'approved_by': created_users['finance_off']
            }
        )

        # Invoice 3: Flawed Invoice with Variance Flagged (Demonstrates automated 3-way match failure detection!)
        inv3, _ = Invoice.objects.update_or_create(
            invoice_number='INV-2026-0155-VARIANCE',
            defaults={
                'contract': c_apex,
                'purchase_order': po1,
                'vendor': created_vendors['1A2B3'],
                'invoice_date': date(2026, 10, 10),
                'due_date': date(2026, 11, 10),
                'amount_billed': Decimal('3200000.00'), # Exceeds PO total of $2.5M
                'three_way_match_status': ThreeWayMatchStatus.VARIANCE_DETECTED,
                'variance_amount': Decimal('700000.00'),
                'variance_details': 'Invoice amount $3,200,000.00 exceeds Purchase Order PO-2026-0108 authorized total of $2,500,000.00 by $700,000.00. Automatic payment block initiated.',
                'status': InvoiceStatus.SUBMITTED,
                'wawf_tracking_id': 'WAWF-2026-99210-HOLD',
                'submitted_by': created_users['vendor_apex']
            }
        )

        # 10. CPARS Past Performance Evaluations
        VendorEvaluation.objects.update_or_create(
            vendor=created_vendors['1A2B3'],
            evaluation_period_end=date(2026, 6, 30),
            defaults={
                'contract': c_apex,
                'evaluation_period_start': date(2026, 1, 1),
                'quality_rating': 5,
                'schedule_rating': 4,
                'cost_control_rating': 4,
                'management_rating': 5,
                'regulatory_compliance_rating': 5,
                'overall_score': Decimal('4.60'),
                'evaluator': created_users['contract_mgr'],
                'evaluator_notes': 'Apex Defense delivered high-performance GaN radar modules ahead of critical integration schedule. System exhibited zero calibration failures during Patuxent River range trials. Exemplary CMMC compliance.'
            }
        )
        VendorEvaluation.objects.update_or_create(
            vendor=created_vendors['4K8M9'],
            evaluation_period_end=date(2026, 5, 31),
            defaults={
                'evaluation_period_start': date(2026, 1, 1),
                'quality_rating': 5,
                'schedule_rating': 5,
                'cost_control_rating': 4,
                'management_rating': 5,
                'regulatory_compliance_rating': 5,
                'overall_score': Decimal('4.80'),
                'evaluator': created_users['contract_mgr'],
                'evaluator_notes': 'Sentinel Aerospace continues outstanding support for F-35 cyber hardening. DCAA floor checks found accounting systems fully compliant with FAR Part 30 CAS standards.'
            }
        )

        # 11. Multi-Level Approvals Queue
        app_req, _ = ApprovalRequest.objects.update_or_create(
            entity_identifier='REQ-2026-0988',
            defaults={
                'entity_type': ApprovalEntityType.REQUISITION,
                'entity_id': req_urgent.id,
                'title': 'Emergency Acquisition Authorization: Counter-UAS Jamming Units',
                'urgency': UrgencyLevel.URGENT,
                'current_step': 1,
                'total_steps': 2,
                'status': ApprovalStatus.PENDING,
                'requested_by': created_users['proc_mgr']
            }
        )
        ApprovalStep.objects.update_or_create(
            request=app_req, step_number=1,
            defaults={
                'step_name': 'Air Force Command Technical Review',
                'required_role': 'PROCUREMENT_MANAGER',
                'decision': 'PENDING'
            }
        )
        ApprovalStep.objects.update_or_create(
            request=app_req, step_number=2,
            defaults={
                'step_name': 'DoD Comptroller Financial Certification',
                'required_role': 'FINANCE_OFFICER',
                'decision': 'PENDING'
            }
        )

        # 12. Tactical Notifications
        notifs_data = [
            {
                'recipient': created_users['proc_mgr'],
                'title': 'FLASH: Urgent Operational Need Requisition Submitted',
                'message': 'Requisition REQ-2026-0988 (Counter-UAS Jamming Units) has been filed and requires immediate command review.',
                'level': NotificationLevel.DANGER,
                'link_url': f'/procurement/requisitions/{req_urgent.pk}/'
            },
            {
                'recipient': created_users['finance_off'],
                'title': 'Invoice Approved for Disbursal',
                'message': 'Invoice INV-2026-0092 ($1,200,000.00) has passed 3-way match and is ready for payment voucher execution.',
                'level': NotificationLevel.SUCCESS,
                'link_url': '/payments/'
            },
            {
                'recipient': created_users['contract_mgr'],
                'title': '3-Way Match Variance Flagged on Invoice',
                'message': 'Invoice INV-2026-0155-VARIANCE submitted by Apex Defense exceeds Purchase Order by $700,000.00. Payment hold active.',
                'level': NotificationLevel.WARNING,
                'link_url': f'/invoices/{inv3.pk}/'
            },
            {
                'recipient': created_users['vendor_apex'],
                'title': 'CPARS Annual Evaluation Published',
                'message': 'Contracting Officer published official CPARS evaluation for contract FA8650-26-C-1042. Overall Score: 4.60/5.00 (Exceptional).',
                'level': NotificationLevel.INFO,
                'link_url': f'/vendors/{created_vendors["1A2B3"].pk}/'
            }
        ]
        for nd in notifs_data:
            Notification.objects.create(**nd)

        # 13. Audit Trail Logs
        audit_events = [
            {
                'user': created_users['admin'],
                'action': AuditAction.LOGIN,
                'entity_type': 'DefenseSystem',
                'entity_id': 'SYS-INIT',
                'entity_repr': 'DoD System Administrator initial security verification and configuration check.',
                'ip_address': '10.240.12.5',
                'classification': 'TOP_SECRET // SCI'
            },
            {
                'user': created_users['contract_mgr'],
                'action': AuditAction.CREATE,
                'entity_type': 'Contract',
                'entity_id': str(c_apex.id),
                'entity_repr': f'Defense Contract {c_apex.contract_number} awarded to Apex Defense ($14,500,000.00)',
                'ip_address': '10.240.18.22',
                'classification': 'CUI // CONTROLLED'
            },
            {
                'user': created_users['finance_off'],
                'action': AuditAction.DISBURSE,
                'entity_type': 'PaymentVoucher',
                'entity_id': 'PV-2026-0319',
                'entity_repr': 'DFAS Automated Clearinghouse payment of $2,500,000.00 disbursed under trace ACH-20260625-DFAS-99120',
                'ip_address': '10.240.45.101',
                'classification': 'CUI // FINANCIAL'
            },
            {
                'user': created_users['auditor'],
                'action': AuditAction.SECURITY_ALERT,
                'entity_type': 'Invoice',
                'entity_id': str(inv3.id),
                'entity_repr': 'DCAA 3-Way Match Variance detected on Invoice INV-2026-0155-VARIANCE. Discrepancy: +$700,000.00',
                'ip_address': '10.240.90.15',
                'classification': 'CUI // DEFENSE SENSITIVE'
            }
        ]
        for ae in audit_events:
            AuditLog.objects.create(
                user=ae['user'],
                username_cache=ae['user'].username,
                action=ae['action'],
                entity_type=ae['entity_type'],
                entity_id=ae['entity_id'],
                entity_repr=ae['entity_repr'],
                ip_address=ae['ip_address'],
                classification=ae['classification']
            )

        self.stdout.write(self.style.SUCCESS("Defense data seeded successfully!"))
        self.stdout.write(self.style.SUCCESS("Users created (Password for all: DefenseSecure2026!):"))
        self.stdout.write(" - admin (System Administrator - TS/SCI)")
        self.stdout.write(" - proc_mgr (Procurement Manager - Secret)")
        self.stdout.write(" - contract_mgr (Contracting Officer - Secret)")
        self.stdout.write(" - finance_off (Finance Officer - Secret)")
        self.stdout.write(" - auditor (DCAA Compliance Auditor - Secret)")
        self.stdout.write(" - vendor_apex (Vendor Rep - Apex Defense Systems)")
        self.stdout.write(" - vendor_sentinel (Vendor Rep - Sentinel Aerospace)")
