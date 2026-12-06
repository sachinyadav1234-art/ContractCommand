# ContractCommand — Synthetic Dataset & Data Dictionary

**GitHub Repository:** [https://github.com/sachinyadav1234-art/ContractCommand](https://github.com/sachinyadav1234-art/ContractCommand)

All datasets in `dataset_tables/` are 100% synthetic DoD/FAR procurement records exported directly from the ContractCommand application database.

## 1. Database Tables Summary

| App | Django Model | SQL Table Name | Records | Columns |
| :--- | :--- | :--- | :---: | :---: |
| `accounts` | `User` | `defense_users` | 7 | 18 |
| `vendors` | `Vendor` | `defense_vendors` | 6 | 25 |
| `vendors` | `VendorEvaluation` | `defense_vendor_evaluations` | 4 | 14 |
| `vendors` | `VendorDocument` | `defense_vendor_documents` | 0 | 9 |
| `procurement` | `ProcurementPlan` | `defense_procurement_plans` | 1 | 13 |
| `procurement` | `PurchaseRequisition` | `defense_purchase_requisitions` | 5 | 14 |
| `procurement` | `RequisitionItem` | `defense_requisition_items` | 5 | 9 |
| `procurement` | `Solicitation` | `defense_solicitations` | 1 | 16 |
| `procurement` | `BidProposal` | `defense_bid_proposals` | 0 | 14 |
| `contracts` | `Contract` | `defense_contracts` | 6 | 23 |
| `contracts` | `ContractLineItem` | `defense_contract_clins` | 4 | 12 |
| `contracts` | `ContractAmendment` | `defense_contract_amendments` | 2 | 12 |
| `contracts` | `ContractMilestone` | `defense_contract_milestones` | 2 | 10 |
| `orders` | `PurchaseOrder` | `defense_purchase_orders` | 3 | 15 |
| `orders` | `POLineItem` | `defense_po_line_items` | 2 | 9 |
| `orders` | `ReceivingReport` | `defense_receiving_reports` | 2 | 13 |
| `invoices` | `Invoice` | `defense_invoices` | 6 | 18 |
| `invoices` | `InvoiceLineItem` | `defense_invoice_line_items` | 3 | 8 |
| `payments` | `PaymentVoucher` | `defense_payment_vouchers` | 3 | 12 |
| `payments` | `BudgetLedger` | `defense_budget_ledger` | 4 | 9 |
| `approvals` | `ApprovalRequest` | `defense_approval_requests` | 2 | 13 |
| `approvals` | `ApprovalStep` | `defense_approval_steps` | 4 | 10 |
| `notifications` | `Notification` | `defense_notifications` | 4 | 8 |
| `audit` | `AuditLog` | `defense_audit_logs` | 108 | 13 |

## 2. Field-Level Data Dictionary

| Table | Column | Type | PK | Nullable | FK Target | Notes / Choices |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| `defense_users` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_users` | `last_login` | `DateTimeField` | NO | YES | `-` | - |
| `defense_users` | `is_superuser` | `BooleanField` | NO | NO | `-` | Designates that this user has all permissions without explicitly assigning them. |
| `defense_users` | `username` | `CharField` | NO | NO | `-` | Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only. |
| `defense_users` | `first_name` | `CharField` | NO | NO | `-` | - |
| `defense_users` | `last_name` | `CharField` | NO | NO | `-` | - |
| `defense_users` | `email` | `CharField` | NO | NO | `-` | - |
| `defense_users` | `is_staff` | `BooleanField` | NO | NO | `-` | Designates whether the user can log into this admin site. |
| `defense_users` | `is_active` | `BooleanField` | NO | NO | `-` | Designates whether this user should be treated as active. Unselect this instead of deleting accounts. |
| `defense_users` | `date_joined` | `DateTimeField` | NO | NO | `-` | - |
| `defense_users` | `role` | `CharField` | NO | NO | `-` | ADMIN=System Administrator; PROCUREMENT_MANAGER=Procurement Manager; CONTRACT_MANAGER=Contract Manager; FINANCE_OFFICER=Finance Officer; AUDITOR=Compliance Auditor; VENDOR=Vendor Representative |
| `defense_users` | `phone` | `CharField` | NO | NO | `-` | Official contact phone number |
| `defense_users` | `rank_or_title` | `CharField` | NO | NO | `-` | Military rank or civilian title (e.g., GS-14 Contracting Officer, LTC, VP Defense Solutions) |
| `defense_users` | `clearance_level` | `CharField` | NO | NO | `-` | UNCLASSIFIED=Unclassified; CONFIDENTIAL=Confidential; SECRET=Secret; TOP_SECRET=Top Secret; TOP_SECRET_SCI=Top Secret / SCI |
| `defense_users` | `agency_or_branch` | `CharField` | NO | NO | `-` | Military branch, defense agency, or command (e.g. NAVAIR, AFMC, DLA, Army Contracting Command) |
| `defense_users` | `vendor` | `ForeignKey` | NO | YES | `defense_vendors` | Associated vendor entity for VENDOR role accounts |
| `defense_users` | `badge_number` | `CharField` | NO | NO | `-` | Defense DoD ID / CAC / Badge number |
| `defense_users` | `is_mfa_enabled` | `BooleanField` | NO | NO | `-` | Multi-factor authentication status |
| `defense_vendors` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_vendors` | `legal_name` | `CharField` | NO | NO | `-` | Official legal registered corporate name |
| `defense_vendors` | `dba_name` | `CharField` | NO | NO | `-` | Doing Business As (if applicable) |
| `defense_vendors` | `cage_code` | `CharField` | NO | NO | `-` | Commercial and Government Entity (CAGE) Code (5 alphanumeric characters) |
| `defense_vendors` | `uei` | `CharField` | NO | NO | `-` | SAM.gov Unique Entity Identifier (12 characters) |
| `defense_vendors` | `duns_number` | `CharField` | NO | NO | `-` | Data Universal Numbering System (DUNS) |
| `defense_vendors` | `tax_id` | `CharField` | NO | NO | `-` | Federal Employer Identification Number (FEIN/EIN) |
| `defense_vendors` | `business_type` | `CharField` | NO | NO | `-` | LARGE_PRIME=Large Prime Defense Contractor; SMALL_BUSINESS=Small Business; SDVOSB=Service-Disabled Veteran-Owned Small Business; VOSB=Veteran-Owned Small Business; WOSB=Women-Owned Small Business; SDB_8A=Small Disadvantaged Business (8a); HUBZONE=HUBZone Certified Enterprise |
| `defense_vendors` | `facility_clearance` | `CharField` | NO | NO | `-` | UNCLASSIFIED=Unclassified; CONFIDENTIAL=Confidential; SECRET=Secret (FCL); TOP_SECRET=Top Secret (FCL); TOP_SECRET_SCI=Top Secret / SCI (FCL) |
| `defense_vendors` | `cmmc_level` | `CharField` | NO | NO | `-` | NONE=Not Certified; LEVEL_1=CMMC Level 1 (Foundational - FCI); LEVEL_2=CMMC Level 2 (Advanced - CUI / NIST SP 800-171); LEVEL_3=CMMC Level 3 (Expert - NIST SP 800-172) |
| `defense_vendors` | `is_itar_registered` | `BooleanField` | NO | NO | `-` | International Traffic in Arms Regulations registration with DDTC |
| `defense_vendors` | `naics_codes` | `CharField` | NO | NO | `-` | Primary NAICS codes (comma-separated, e.g., 336411 Aircraft Mfg, 541330 Engineering) |
| `defense_vendors` | `primary_contact_name` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `primary_contact_email` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `primary_contact_phone` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `address_line1` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `city` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `state` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `postal_code` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `country` | `CharField` | NO | NO | `-` | - |
| `defense_vendors` | `capabilities_statement` | `TextField` | NO | NO | `-` | Overview of defense manufacturing, aerospace engineering, R&D, or cyber capabilities. |
| `defense_vendors` | `status` | `CharField` | NO | NO | `-` | PENDING_REVIEW=Pending Compliance Review; ACTIVE_CLEARED=Active / Cleared; PROBATION=Conditional / Probation; SUSPENDED=Suspended; DEBARRED=Debarred / Ineligible |
| `defense_vendors` | `debarred_reason` | `TextField` | NO | NO | `-` | FAR 9.4 debarment or suspension rationale |
| `defense_vendors` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_vendors` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_vendor_evaluations` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_vendor_evaluations` | `vendor` | `ForeignKey` | NO | NO | `defense_vendors` | - |
| `defense_vendor_evaluations` | `contract` | `ForeignKey` | NO | YES | `defense_contracts` | - |
| `defense_vendor_evaluations` | `evaluation_period_start` | `DateField` | NO | NO | `-` | - |
| `defense_vendor_evaluations` | `evaluation_period_end` | `DateField` | NO | NO | `-` | - |
| `defense_vendor_evaluations` | `quality_rating` | `PositiveSmallIntegerField` | NO | NO | `-` | 1=1 - Unsatisfactory; 2=2 - Marginal; 3=3 - Satisfactory; 4=4 - Very Good; 5=5 - Exceptional |
| `defense_vendor_evaluations` | `schedule_rating` | `PositiveSmallIntegerField` | NO | NO | `-` | 1=1 - Unsatisfactory; 2=2 - Marginal; 3=3 - Satisfactory; 4=4 - Very Good; 5=5 - Exceptional |
| `defense_vendor_evaluations` | `cost_control_rating` | `PositiveSmallIntegerField` | NO | NO | `-` | 1=1 - Unsatisfactory; 2=2 - Marginal; 3=3 - Satisfactory; 4=4 - Very Good; 5=5 - Exceptional |
| `defense_vendor_evaluations` | `management_rating` | `PositiveSmallIntegerField` | NO | NO | `-` | 1=1 - Unsatisfactory; 2=2 - Marginal; 3=3 - Satisfactory; 4=4 - Very Good; 5=5 - Exceptional |
| `defense_vendor_evaluations` | `regulatory_compliance_rating` | `PositiveSmallIntegerField` | NO | NO | `-` | 1=1 - Unsatisfactory; 2=2 - Marginal; 3=3 - Satisfactory; 4=4 - Very Good; 5=5 - Exceptional |
| `defense_vendor_evaluations` | `overall_score` | `DecimalField` | NO | NO | `-` | - |
| `defense_vendor_evaluations` | `evaluator` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_vendor_evaluations` | `evaluator_notes` | `TextField` | NO | NO | `-` | Detailed CPARS narrative justifying ratings |
| `defense_vendor_evaluations` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_vendor_documents` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_vendor_documents` | `vendor` | `ForeignKey` | NO | NO | `defense_vendors` | - |
| `defense_vendor_documents` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_vendor_documents` | `doc_type` | `CharField` | NO | NO | `-` | CAPABILITY_BRIEF=Defense Capability Briefing; SECURITY_ACCREDITATION=DCSA Facility Clearance Letter; ISO_AS9100=AS9100D / ISO 9001 Quality Certificate; SAM_REGISTRATION=SAM.gov Active Registration Extract; TAX_W9=IRS Form W-9 / Tax ID Verification; CYBER_CMMC=CMMC 2.0 Assessment Verification; OTHER=Other Compliance Document |
| `defense_vendor_documents` | `document_file` | `FileField` | NO | YES | `-` | - |
| `defense_vendor_documents` | `external_url` | `CharField` | NO | NO | `-` | Secure DoD document repository URL or e-vault link |
| `defense_vendor_documents` | `expiration_date` | `DateField` | NO | YES | `-` | - |
| `defense_vendor_documents` | `is_verified` | `BooleanField` | NO | NO | `-` | - |
| `defense_vendor_documents` | `uploaded_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_procurement_plans` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_procurement_plans` | `plan_number` | `CharField` | NO | NO | `-` | e.g. PP-FY26-AFMC-001 |
| `defense_procurement_plans` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_procurement_plans` | `fiscal_year` | `PositiveIntegerField` | NO | NO | `-` | - |
| `defense_procurement_plans` | `agency_branch` | `CharField` | NO | NO | `-` | Service branch, commands, or defense agency |
| `defense_procurement_plans` | `estimated_budget` | `DecimalField` | NO | NO | `-` | - |
| `defense_procurement_plans` | `approved_budget` | `DecimalField` | NO | NO | `-` | - |
| `defense_procurement_plans` | `strategy_summary` | `TextField` | NO | NO | `-` | Acquisition strategy, risk management, and competitive approach |
| `defense_procurement_plans` | `target_quarter` | `CharField` | NO | NO | `-` | Q1=FY Q1; Q2=FY Q2; Q3=FY Q3; Q4=FY Q4 |
| `defense_procurement_plans` | `status` | `CharField` | NO | NO | `-` | DRAFT=Draft; SUBMITTED=Submitted for Branch Approval; APPROVED=Approved / Funded; ACTIVE=Active Procurement; COMPLETED=Completed; CANCELLED=Cancelled |
| `defense_procurement_plans` | `created_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_procurement_plans` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_procurement_plans` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_purchase_requisitions` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_purchase_requisitions` | `requisition_number` | `CharField` | NO | NO | `-` | e.g. REQ-2026-0412 |
| `defense_purchase_requisitions` | `plan` | `ForeignKey` | NO | YES | `defense_procurement_plans` | - |
| `defense_purchase_requisitions` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_purchase_requisitions` | `department_or_unit` | `CharField` | NO | NO | `-` | - |
| `defense_purchase_requisitions` | `requestor` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_purchase_requisitions` | `priority` | `CharField` | NO | NO | `-` | ROUTINE=Routine (Priority 05-15); PRIORITY=High Priority (Priority 02-04); URGENT=Urgent Operational Need (UON / Priority 01) |
| `defense_purchase_requisitions` | `estimated_cost` | `DecimalField` | NO | NO | `-` | - |
| `defense_purchase_requisitions` | `accounting_code` | `CharField` | NO | NO | `-` | Defense Accounting Line of Effort / ACRN / Line of Accounting (LOA) |
| `defense_purchase_requisitions` | `justification` | `TextField` | NO | NO | `-` | Mission operational need statement and justification |
| `defense_purchase_requisitions` | `required_delivery_date` | `DateField` | NO | NO | `-` | - |
| `defense_purchase_requisitions` | `status` | `CharField` | NO | NO | `-` | DRAFT=Draft; PENDING_APPROVAL=Pending Leadership Approval; APPROVED=Approved for Solicitation; REJECTED=Returned / Disapproved; SOLICITATION_ISSUED=Solicitation Issued; CLOSED=Fulfilled & Closed |
| `defense_purchase_requisitions` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_purchase_requisitions` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_requisition_items` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_requisition_items` | `requisition` | `ForeignKey` | NO | NO | `defense_purchase_requisitions` | - |
| `defense_requisition_items` | `item_number` | `PositiveIntegerField` | NO | NO | `-` | - |
| `defense_requisition_items` | `part_number` | `CharField` | NO | NO | `-` | NSN (National Stock Number) or MFR Part # |
| `defense_requisition_items` | `description` | `TextField` | NO | NO | `-` | - |
| `defense_requisition_items` | `quantity` | `DecimalField` | NO | NO | `-` | - |
| `defense_requisition_items` | `unit_of_measure` | `CharField` | NO | NO | `-` | - |
| `defense_requisition_items` | `estimated_unit_price` | `DecimalField` | NO | NO | `-` | - |
| `defense_requisition_items` | `estimated_total` | `DecimalField` | NO | NO | `-` | - |
| `defense_solicitations` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_solicitations` | `solicitation_number` | `CharField` | NO | NO | `-` | e.g. W911QX-26-R-0045 |
| `defense_solicitations` | `requisition` | `ForeignKey` | NO | YES | `defense_purchase_requisitions` | - |
| `defense_solicitations` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_solicitations` | `solicitation_type` | `CharField` | NO | NO | `-` | RFP=Request for Proposal (FAR Part 15); RFQ=Request for Quotation (FAR Part 13); IFB=Invitation for Bids (FAR Part 14); IDIQ=Indefinite Delivery / Indefinite Quantity (FAR 16.5); OTA=Other Transaction Authority (10 U.S.C. 4022) |
| `defense_solicitations` | `set_aside_type` | `CharField` | NO | NO | `-` | NONE=Full and Open Competition (Unrestricted); SMALL_BUSINESS=Total Small Business Set-Aside; SDVOSB=Service-Disabled Veteran-Owned Set-Aside; WOSB=Women-Owned Small Business Set-Aside; SDB_8A=8(a) Business Development Program Direct/Competitive; HUBZONE=HUBZone Set-Aside |
| `defense_solicitations` | `classification_required` | `CharField` | NO | NO | `-` | UNCLASSIFIED=Unclassified; CONFIDENTIAL=Confidential; SECRET=Secret; TOP_SECRET=Top Secret; TOP_SECRET_SCI=Top Secret / SCI |
| `defense_solicitations` | `naics_code` | `CharField` | NO | NO | `-` | - |
| `defense_solicitations` | `issue_date` | `DateField` | NO | NO | `-` | - |
| `defense_solicitations` | `closing_date` | `DateTimeField` | NO | NO | `-` | - |
| `defense_solicitations` | `statement_of_work` | `TextField` | NO | NO | `-` | Detailed Statement of Work (SOW) / Performance Work Statement (PWS) |
| `defense_solicitations` | `evaluation_criteria` | `TextField` | NO | NO | `-` | Section M - Evaluation Factors for Award (e.g. Best Value Tradeoff) |
| `defense_solicitations` | `contracting_officer` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_solicitations` | `status` | `CharField` | NO | NO | `-` | DRAFT=Draft SOW / Prep; PUBLISHED=Published / Open for Proposals; EVALUATION=Under Source Selection Evaluation; AWARDED=Contract Awarded; CANCELLED=Cancelled |
| `defense_solicitations` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_solicitations` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_bid_proposals` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_bid_proposals` | `solicitation` | `ForeignKey` | NO | NO | `defense_solicitations` | - |
| `defense_bid_proposals` | `vendor` | `ForeignKey` | NO | NO | `defense_vendors` | - |
| `defense_bid_proposals` | `proposal_reference` | `CharField` | NO | NO | `-` | Vendor internal reference (e.g. APEX-PR-2026-99) |
| `defense_bid_proposals` | `proposed_amount` | `DecimalField` | NO | NO | `-` | - |
| `defense_bid_proposals` | `technical_proposal_summary` | `TextField` | NO | NO | `-` | Executive summary of technical approach and system architecture |
| `defense_bid_proposals` | `compliance_certification` | `BooleanField` | NO | NO | `-` | Certifies FAR/DFARS compliance, Section 889 compliance, and clean debarment status |
| `defense_bid_proposals` | `submission_date` | `DateTimeField` | NO | NO | `-` | - |
| `defense_bid_proposals` | `technical_score` | `DecimalField` | NO | YES | `-` | - |
| `defense_bid_proposals` | `past_performance_score` | `DecimalField` | NO | YES | `-` | - |
| `defense_bid_proposals` | `price_score` | `DecimalField` | NO | YES | `-` | - |
| `defense_bid_proposals` | `total_evaluation_score` | `DecimalField` | NO | YES | `-` | - |
| `defense_bid_proposals` | `status` | `CharField` | NO | NO | `-` | SUBMITTED=Submitted; UNDER_REVIEW=Under Technical & Cost Review; SHORTLISTED=Competitive Range / Shortlisted; SELECTED_FOR_AWARD=Selected for Contract Award; REJECTED=Unsuccessful Offeror |
| `defense_bid_proposals` | `evaluator_notes` | `TextField` | NO | NO | `-` | Source Selection Evaluation Board (SSEB) findings |
| `defense_contracts` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_contracts` | `contract_number` | `CharField` | NO | NO | `-` | Standard DoD Procurement Instrument Identifier (PIID) e.g. FA8650-26-C-1042 |
| `defense_contracts` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_contracts` | `contract_type` | `CharField` | NO | NO | `-` | FFP=Firm-Fixed-Price (FFP / FAR 16.202); CPFF=Cost-Plus-Fixed-Fee (CPFF / FAR 16.306); TM=Time-and-Materials (T&M / FAR 16.601); CPIF=Cost-Plus-Incentive-Fee (CPIF / FAR 16.405); IDIQ=Indefinite-Delivery / Indefinite-Quantity (IDIQ / FAR 16.5) |
| `defense_contracts` | `solicitation` | `ForeignKey` | NO | YES | `defense_solicitations` | - |
| `defense_contracts` | `requisition` | `ForeignKey` | NO | YES | `defense_purchase_requisitions` | - |
| `defense_contracts` | `vendor` | `ForeignKey` | NO | NO | `defense_vendors` | - |
| `defense_contracts` | `contracting_officer` | `ForeignKey` | NO | YES | `defense_users` | Warranted Contracting Officer (KO) |
| `defense_contracts` | `program_manager` | `ForeignKey` | NO | YES | `defense_users` | Government Program Manager (PM) / COR |
| `defense_contracts` | `security_classification` | `CharField` | NO | NO | `-` | UNCLASSIFIED=Unclassified // CUI; CONFIDENTIAL=Confidential; SECRET=Secret; TOP_SECRET=Top Secret; TOP_SECRET_SCI=Top Secret / SCI |
| `defense_contracts` | `total_contract_value` | `DecimalField` | NO | NO | `-` | Total ceiling or negotiated value |
| `defense_contracts` | `obligated_amount` | `DecimalField` | NO | NO | `-` | Total funds legally obligated to date |
| `defense_contracts` | `invoiced_amount` | `DecimalField` | NO | NO | `-` | Cumulative total submitted on invoices |
| `defense_contracts` | `paid_amount` | `DecimalField` | NO | NO | `-` | Cumulative total disbursed to vendor |
| `defense_contracts` | `effective_date` | `DateField` | NO | NO | `-` | - |
| `defense_contracts` | `target_completion_date` | `DateField` | NO | NO | `-` | - |
| `defense_contracts` | `actual_completion_date` | `DateField` | NO | YES | `-` | - |
| `defense_contracts` | `special_provisions` | `TextField` | NO | NO | `-` | DFARS 252.204-7012 (Safeguarding CDI), ITAR, FAR 52.204-21, CMMC compliance clauses |
| `defense_contracts` | `status` | `CharField` | NO | NO | `-` | DRAFT=Drafting; UNDER_REVIEW=Legal & Contracting Review; PENDING_AWARD=Pending Formal Award Signature; ACTIVE=Active / In-Execution; AMENDMENT_PENDING=Amendment Pending; ON_HOLD=Suspended / Stop Work Order; COMPLETED=Completed / Closeout in Progress; CLOSED_OUT=Closed Out (Final DCMA/DCAA Audit Complete); TERMINATED=Terminated (Convenience or Default) |
| `defense_contracts` | `closeout_date` | `DateField` | NO | YES | `-` | - |
| `defense_contracts` | `closeout_notes` | `TextField` | NO | NO | `-` | Final inventory, patent clearance, and de-obligation notes |
| `defense_contracts` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_contracts` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_contract_clins` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_contract_clins` | `contract` | `ForeignKey` | NO | NO | `defense_contracts` | - |
| `defense_contract_clins` | `clin_number` | `CharField` | NO | NO | `-` | 4-digit standard DoD CLIN (e.g. 0001, 0002) |
| `defense_contract_clins` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_contract_clins` | `description` | `TextField` | NO | NO | `-` | - |
| `defense_contract_clins` | `clin_type` | `CharField` | NO | NO | `-` | SUPPLIES=Hardware & Supplies; SERVICES=Technical Services; R_AND_D=Research & Development; DATA_CDRL=Contract Data Requirements List (CDRL); TRAVEL_ODC=Travel & Other Direct Costs (ODC) |
| `defense_contract_clins` | `quantity` | `DecimalField` | NO | NO | `-` | - |
| `defense_contract_clins` | `unit_of_measure` | `CharField` | NO | NO | `-` | - |
| `defense_contract_clins` | `unit_price` | `DecimalField` | NO | NO | `-` | - |
| `defense_contract_clins` | `total_price` | `DecimalField` | NO | NO | `-` | - |
| `defense_contract_clins` | `funding_code` | `CharField` | NO | NO | `-` | Accounting Classification Reference Number (ACRN) / LOA |
| `defense_contract_clins` | `is_funded` | `BooleanField` | NO | NO | `-` | - |
| `defense_contract_amendments` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_contract_amendments` | `contract` | `ForeignKey` | NO | NO | `defense_contracts` | - |
| `defense_contract_amendments` | `amendment_number` | `CharField` | NO | NO | `-` | e.g. P00001, P00002 or A00001 |
| `defense_contract_amendments` | `amendment_type` | `CharField` | NO | NO | `-` | ADMINISTRATIVE=Administrative Modification; SUPPLEMENTAL=Bilateral Supplemental Agreement (P-Series); CHANGE_ORDER=Unilateral Change Order; FUNDING_ACTION=Incremental Funding De-obligation / Obligation; EXERCISE_OPTION=Exercise of Contract Option Period; TERMINATION=Partial or Total Termination |
| `defense_contract_amendments` | `effective_date` | `DateField` | NO | NO | `-` | - |
| `defense_contract_amendments` | `value_change` | `DecimalField` | NO | NO | `-` | Net dollar amount added (positive) or de-obligated (negative) |
| `defense_contract_amendments` | `revised_completion_date` | `DateField` | NO | YES | `-` | - |
| `defense_contract_amendments` | `scope_description` | `TextField` | NO | NO | `-` | Description of changes in scope, specifications, or terms |
| `defense_contract_amendments` | `justification` | `TextField` | NO | NO | `-` | - |
| `defense_contract_amendments` | `approved_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_contract_amendments` | `is_executed` | `BooleanField` | NO | NO | `-` | - |
| `defense_contract_amendments` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_contract_milestones` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_contract_milestones` | `contract` | `ForeignKey` | NO | NO | `defense_contracts` | - |
| `defense_contract_milestones` | `milestone_code` | `CharField` | NO | NO | `-` | e.g. CDR-MS-01 (Critical Design Review) |
| `defense_contract_milestones` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_contract_milestones` | `due_date` | `DateField` | NO | NO | `-` | - |
| `defense_contract_milestones` | `deliverable_description` | `TextField` | NO | NO | `-` | Technical data package, hardware prototype, test report, etc. |
| `defense_contract_milestones` | `associated_value` | `DecimalField` | NO | NO | `-` | - |
| `defense_contract_milestones` | `status` | `CharField` | NO | NO | `-` | SCHEDULED=Scheduled; IN_PROGRESS=In Progress; SUBMITTED=Submitted for Acceptance; ACCEPTED=Accepted & Approved; REVISE=Returned for Rework |
| `defense_contract_milestones` | `acceptance_date` | `DateField` | NO | YES | `-` | - |
| `defense_contract_milestones` | `accepted_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_purchase_orders` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_purchase_orders` | `po_number` | `CharField` | NO | NO | `-` | e.g. PO-2026-0108 |
| `defense_purchase_orders` | `contract` | `ForeignKey` | NO | NO | `defense_contracts` | - |
| `defense_purchase_orders` | `vendor` | `ForeignKey` | NO | NO | `defense_vendors` | - |
| `defense_purchase_orders` | `issue_date` | `DateField` | NO | NO | `-` | - |
| `defense_purchase_orders` | `delivery_deadline` | `DateField` | NO | NO | `-` | - |
| `defense_purchase_orders` | `fob_point` | `CharField` | NO | NO | `-` | ORIGIN=F.O.B. Origin (Vendor Facility); DESTINATION=F.O.B. Destination (Government Depot) |
| `defense_purchase_orders` | `shipping_address` | `TextField` | NO | NO | `-` | - |
| `defense_purchase_orders` | `billing_address` | `TextField` | NO | NO | `-` | - |
| `defense_purchase_orders` | `total_amount` | `DecimalField` | NO | NO | `-` | - |
| `defense_purchase_orders` | `issued_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_purchase_orders` | `status` | `CharField` | NO | NO | `-` | DRAFT=Draft; ISSUED=Issued to Vendor; ACKNOWLEDGED=Acknowledged by Vendor; PARTIALLY_FULFILLED=Partially Received; FULFILLED=Fully Received & Inspected; CANCELLED=Cancelled |
| `defense_purchase_orders` | `special_instructions` | `TextField` | NO | NO | `-` | ITAR markings, packaging spec MIL-STD-2073, etc. |
| `defense_purchase_orders` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_purchase_orders` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_po_line_items` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_po_line_items` | `po` | `ForeignKey` | NO | NO | `defense_purchase_orders` | - |
| `defense_po_line_items` | `item_number` | `PositiveIntegerField` | NO | NO | `-` | - |
| `defense_po_line_items` | `clin` | `ForeignKey` | NO | YES | `defense_contract_clins` | - |
| `defense_po_line_items` | `description` | `TextField` | NO | NO | `-` | - |
| `defense_po_line_items` | `quantity_ordered` | `DecimalField` | NO | NO | `-` | - |
| `defense_po_line_items` | `quantity_received` | `DecimalField` | NO | NO | `-` | - |
| `defense_po_line_items` | `unit_price` | `DecimalField` | NO | NO | `-` | - |
| `defense_po_line_items` | `total_price` | `DecimalField` | NO | NO | `-` | - |
| `defense_receiving_reports` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_receiving_reports` | `report_number` | `CharField` | NO | NO | `-` | e.g. DD250-2026-0089 |
| `defense_receiving_reports` | `purchase_order` | `ForeignKey` | NO | NO | `defense_purchase_orders` | - |
| `defense_receiving_reports` | `inspection_location` | `CharField` | NO | NO | `-` | - |
| `defense_receiving_reports` | `received_date` | `DateField` | NO | NO | `-` | - |
| `defense_receiving_reports` | `quantity_accepted` | `DecimalField` | NO | NO | `-` | - |
| `defense_receiving_reports` | `quantity_rejected` | `DecimalField` | NO | NO | `-` | - |
| `defense_receiving_reports` | `rejection_reason` | `TextField` | NO | NO | `-` | - |
| `defense_receiving_reports` | `conforms_to_spec` | `BooleanField` | NO | NO | `-` | Items meet Military Specifications / Statement of Work conformance |
| `defense_receiving_reports` | `inspector_officer` | `ForeignKey` | NO | YES | `defense_users` | DCMA QA Specialist or Military Receiving Officer |
| `defense_receiving_reports` | `dd_form_250_certified` | `BooleanField` | NO | NO | `-` | Official DD Form 250 certification verified |
| `defense_receiving_reports` | `notes` | `TextField` | NO | NO | `-` | - |
| `defense_receiving_reports` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_invoices` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_invoices` | `invoice_number` | `CharField` | NO | NO | `-` | Vendor billing invoice number |
| `defense_invoices` | `contract` | `ForeignKey` | NO | NO | `defense_contracts` | - |
| `defense_invoices` | `purchase_order` | `ForeignKey` | NO | YES | `defense_purchase_orders` | - |
| `defense_invoices` | `vendor` | `ForeignKey` | NO | NO | `defense_vendors` | - |
| `defense_invoices` | `invoice_date` | `DateField` | NO | NO | `-` | - |
| `defense_invoices` | `due_date` | `DateField` | NO | NO | `-` | Net 30 compliance per Prompt Payment Act (5 CFR 1315) |
| `defense_invoices` | `amount_billed` | `DecimalField` | NO | NO | `-` | - |
| `defense_invoices` | `three_way_match_status` | `CharField` | NO | NO | `-` | PENDING=Pending 3-Way Match Validation; MATCHED_VALID=3-Way Match Verified (Contract + PO + DD250); VARIANCE_DETECTED=Variance Detected (Quantity or Price Mismatch); MANUALLY_OVERRIDDEN=Contracting Officer Exception Override |
| `defense_invoices` | `variance_amount` | `DecimalField` | NO | NO | `-` | - |
| `defense_invoices` | `variance_details` | `TextField` | NO | NO | `-` | - |
| `defense_invoices` | `status` | `CharField` | NO | NO | `-` | SUBMITTED=Submitted via Vendor Portal; UNDER_REVIEW=Finance / DCAA Review; MATCHED=3-Way Match Passed; APPROVED_FOR_PAYMENT=Approved for Payment Disbursal; REJECTED=Rejected / Returned to Vendor; PAID=Disbursed / Paid |
| `defense_invoices` | `wawf_tracking_id` | `CharField` | NO | NO | `-` | PIEE / Wide Area Workflow (WAWF) Receiving Report & Invoice ID |
| `defense_invoices` | `rejection_reason` | `TextField` | NO | NO | `-` | - |
| `defense_invoices` | `submitted_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_invoices` | `approved_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_invoices` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_invoices` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_invoice_line_items` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_invoice_line_items` | `invoice` | `ForeignKey` | NO | NO | `defense_invoices` | - |
| `defense_invoice_line_items` | `po_item` | `ForeignKey` | NO | YES | `defense_po_line_items` | - |
| `defense_invoice_line_items` | `clin` | `ForeignKey` | NO | YES | `defense_contract_clins` | - |
| `defense_invoice_line_items` | `description` | `TextField` | NO | NO | `-` | - |
| `defense_invoice_line_items` | `quantity_billed` | `DecimalField` | NO | NO | `-` | - |
| `defense_invoice_line_items` | `unit_price` | `DecimalField` | NO | NO | `-` | - |
| `defense_invoice_line_items` | `total_price` | `DecimalField` | NO | NO | `-` | - |
| `defense_payment_vouchers` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_payment_vouchers` | `voucher_number` | `CharField` | NO | NO | `-` | Standard DoD Standard Disbursing Voucher # e.g. PV-2026-0319 |
| `defense_payment_vouchers` | `invoice` | `ForeignKey` | NO | NO | `defense_invoices` | - |
| `defense_payment_vouchers` | `amount` | `DecimalField` | NO | NO | `-` | - |
| `defense_payment_vouchers` | `payment_date` | `DateField` | NO | NO | `-` | - |
| `defense_payment_vouchers` | `payment_method` | `CharField` | NO | NO | `-` | EFT_ACH=Electronic Funds Transfer (DoD ACH / FedNow); FEDWIRE=Federal Reserve Fedwire Transfer; TREASURY_CHECK=U.S. Department of the Treasury Warrant Check |
| `defense_payment_vouchers` | `trace_number` | `CharField` | NO | NO | `-` | Federal Reserve Fedwire IMAD/OMAD or ACH Trace ID |
| `defense_payment_vouchers` | `disbursing_station_symbol` | `CharField` | NO | NO | `-` | Disbursing Station Symbol Number (DSSN) per DoD FMR |
| `defense_payment_vouchers` | `status` | `CharField` | NO | NO | `-` | SCHEDULED=Scheduled in DFAS Pay System; PROCESSING=Processing with Treasury; DISBURSED=Disbursed / Paid in Full; FAILED=ACH Return / Payment Failed; CANCELLED=Cancelled |
| `defense_payment_vouchers` | `authorized_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_payment_vouchers` | `notes` | `TextField` | NO | NO | `-` | - |
| `defense_payment_vouchers` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_budget_ledger` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_budget_ledger` | `fiscal_year` | `PositiveIntegerField` | NO | NO | `-` | - |
| `defense_budget_ledger` | `account_code` | `CharField` | NO | NO | `-` | e.g. AF-3600-RDTE-CYBER |
| `defense_budget_ledger` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_budget_ledger` | `agency_component` | `CharField` | NO | NO | `-` | - |
| `defense_budget_ledger` | `total_appropriation` | `DecimalField` | NO | NO | `-` | - |
| `defense_budget_ledger` | `committed_amount` | `DecimalField` | NO | NO | `-` | - |
| `defense_budget_ledger` | `obligated_amount` | `DecimalField` | NO | NO | `-` | - |
| `defense_budget_ledger` | `disbursed_amount` | `DecimalField` | NO | NO | `-` | - |
| `defense_approval_requests` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_approval_requests` | `entity_type` | `CharField` | NO | NO | `-` | REQUISITION=Purchase Requisition; SOLICITATION=RFP / Solicitation Award; CONTRACT=Defense Contract Award; AMENDMENT=Contract Modification / Amendment; PURCHASE_ORDER=Purchase Order; INVOICE=Vendor Invoice |
| `defense_approval_requests` | `entity_id` | `PositiveIntegerField` | NO | NO | `-` | Primary key of referenced entity |
| `defense_approval_requests` | `entity_identifier` | `CharField` | NO | NO | `-` | e.g. REQ-2026-0412, FA8650-26-C-1042 |
| `defense_approval_requests` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_approval_requests` | `urgency` | `CharField` | NO | NO | `-` | ROUTINE=Routine; PRIORITY=Priority; URGENT=Flash / Urgent Operational Need |
| `defense_approval_requests` | `current_step` | `PositiveIntegerField` | NO | NO | `-` | - |
| `defense_approval_requests` | `total_steps` | `PositiveIntegerField` | NO | NO | `-` | - |
| `defense_approval_requests` | `status` | `CharField` | NO | NO | `-` | PENDING=Pending Multi-Level Approval; APPROVED=Approved & Authorized; REJECTED=Disapproved / Rejected; RETURNED=Returned for Revision |
| `defense_approval_requests` | `requested_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_approval_requests` | `final_decision_date` | `DateTimeField` | NO | YES | `-` | - |
| `defense_approval_requests` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_approval_requests` | `updated_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_approval_steps` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_approval_steps` | `request` | `ForeignKey` | NO | NO | `defense_approval_requests` | - |
| `defense_approval_steps` | `step_number` | `PositiveIntegerField` | NO | NO | `-` | - |
| `defense_approval_steps` | `step_name` | `CharField` | NO | NO | `-` | e.g. Technical Director Review, Legal Counsel, Comptroller |
| `defense_approval_steps` | `required_role` | `CharField` | NO | NO | `-` | - |
| `defense_approval_steps` | `assigned_user` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_approval_steps` | `decision` | `CharField` | NO | NO | `-` | PENDING=Pending Decision; APPROVED=Approved; REJECTED=Disapproved; RETURNED=Returned for Revision |
| `defense_approval_steps` | `comments` | `TextField` | NO | NO | `-` | - |
| `defense_approval_steps` | `actioned_by` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_approval_steps` | `actioned_at` | `DateTimeField` | NO | YES | `-` | - |
| `defense_notifications` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_notifications` | `recipient` | `ForeignKey` | NO | NO | `defense_users` | - |
| `defense_notifications` | `title` | `CharField` | NO | NO | `-` | - |
| `defense_notifications` | `message` | `TextField` | NO | NO | `-` | - |
| `defense_notifications` | `level` | `CharField` | NO | NO | `-` | INFO=Information; SUCCESS=Success; WARNING=Warning / Notice; DANGER=Critical / Urgent |
| `defense_notifications` | `link_url` | `CharField` | NO | NO | `-` | - |
| `defense_notifications` | `is_read` | `BooleanField` | NO | NO | `-` | - |
| `defense_notifications` | `created_at` | `DateTimeField` | NO | NO | `-` | - |
| `defense_audit_logs` | `id` | `BigAutoField` | YES | NO | `-` | - |
| `defense_audit_logs` | `timestamp` | `DateTimeField` | NO | NO | `-` | - |
| `defense_audit_logs` | `user` | `ForeignKey` | NO | YES | `defense_users` | - |
| `defense_audit_logs` | `username_cache` | `CharField` | NO | NO | `-` | - |
| `defense_audit_logs` | `action` | `CharField` | NO | NO | `-` | LOGIN=User Authentication Success; LOGOUT=User Logout; LOGIN_FAILED=Failed Authentication Attempt; CREATE=Entity Created; UPDATE=Entity Modified; DELETE=Entity Removed; STATUS_CHANGE=Lifecycle Status Transition; APPROVE=Workflow Authorization Approved; REJECT=Workflow Authorization Rejected; DISBURSE=Treasury / DFAS Disbursement Executed; SECURITY_ALERT=Security or Compliance Anomaly Flagged |
| `defense_audit_logs` | `entity_type` | `CharField` | NO | NO | `-` | - |
| `defense_audit_logs` | `entity_id` | `CharField` | NO | NO | `-` | - |
| `defense_audit_logs` | `entity_repr` | `CharField` | NO | NO | `-` | - |
| `defense_audit_logs` | `ip_address` | `GenericIPAddressField` | NO | YES | `-` | - |
| `defense_audit_logs` | `user_agent` | `CharField` | NO | NO | `-` | - |
| `defense_audit_logs` | `changes_json` | `JSONField` | NO | NO | `-` | - |
| `defense_audit_logs` | `classification` | `CharField` | NO | NO | `-` | - |
| `defense_audit_logs` | `sha256_hash` | `CharField` | NO | NO | `-` | Cryptographic tamper-evident hash |
