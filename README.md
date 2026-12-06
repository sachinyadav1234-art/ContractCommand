# ContractCommand — Defense Contract & Procurement Management System

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Django 5.1](https://img.shields.io/badge/Django-5.1-092E20.svg)](https://www.djangoproject.com/)
[![DRF 3.17](https://img.shields.io/badge/Django_REST_Framework-3.17-red.svg)](https://www.django-rest-framework.org/)
[![MySQL 8.0](https://img.shields.io/badge/MySQL-8.0-orange.svg)](https://www.mysql.com/)
[![Bootstrap 5.3](https://img.shields.io/badge/Bootstrap-5.3-7952B3.svg)](https://getbootstrap.com/)
[![License: Synthetic Demo](https://img.shields.io/badge/Security-CUI%20%2F%2F%20SYNTHETIC-green.svg)](#)

**GitHub Repository:** [https://github.com/sachinyadav1234-art/ContractCommand](https://github.com/sachinyadav1234-art/ContractCommand)

**ContractCommand** is an enterprise-grade defense acquisition, contracting, and procurement management platform engineered to support the United States Department of Defense (DoD), military service branches (USAF, USN, USA, USSF), and defense industrial base prime contractors.

The system enforces strict compliance with the **Federal Acquisition Regulation (FAR)**, the **Defense Federal Acquisition Regulation Supplement (DFARS)**, the **Prompt Payment Act (5 CFR 1315)**, and **DCAA (Defense Contract Audit Agency)** financial auditability standards.

---

## 🛡️ Key System Capabilities

### 1. Defense Contract Lifecycle Management
- **DoD PIID Tracking:** Manages standard Procurement Instrument Identifiers (e.g., `FA8650-26-C-1042`, `N00019-26-C-0089`).
- **Contract Line Items (CLINs):** 4-digit CLIN structure (`0001`, `0002`) with unit pricing, ACRN accounting codes, funding status, and deliverable categories (Supplies, Services, R&D, CDRL Data).
- **Modifications & Amendments:** Tracks unilateral and bilateral P-series modifications (`P00001`, `P00002`), incremental funding changes, ceiling adjustments, and period of performance extensions.
- **Milestones & Deliverables:** CDR/PDR milestone tracking with government technical acceptance certificates.
- **Ceiling & Burn Rate Computation:** Real-time visibility into total ceiling value, obligated funding, invoiced balance, and DFAS disbursed amounts.

### 2. Acquisition & Procurement Planning
- **Acquisition Plans:** Fiscal year quarterly planning aligned with command budget authorizations.
- **Purchase Requisitions (PRs / Form 9):** Line of Accounting (LOA) assignment, urgent operational need (UON) prioritization, and multi-line item costing.
- **Competitive Solicitations (RFPs/RFQs):** Statement of Work (SOW) management, Section M evaluation factors, small business set-aside classifications, and secure offeror bid submission.

### 3. Industrial Base & Vendor Evaluation (CPARS)
- **Contractor Registry:** Tracks Commercial and Government Entity (CAGE) codes, SAM.gov Unique Entity Identifiers (UEI), Facility Security Clearances (FCL: Secret, Top Secret), and CMMC 2.0 cybersecurity certifications.
- **CPARS Performance Reporting:** Annual evaluations rated across Technical Quality, Schedule, Cost Control, Management, and Regulatory/Cyber Compliance on a 1.0 to 5.0 scale.

### 4. Purchase Orders & Material Receiving (DD Form 250)
- **Purchase / Delivery Orders:** F.O.B. origin/destination routing, MIL-STD-2073 packaging instructions, and shipping depot tracking.
- **DD Form 250 Material Inspection & Receiving Reports:** Government quality assurance inspection, quantities accepted/rejected, and specification conformance certifications.

### 5. Automated 3-Way Matching Engine
- **Three-Way Match Verification:** Automatically compares the Billed Invoice against the authorized Purchase Order, the DD Form 250 Receiving Report, and the remaining Contract obligated ceiling.
- **Variance Detection:** Automatically detects and flags price discrepancies and quantity over-billing, halting disbursement until resolving contracting officer overrides.

### 6. DFAS Disbursements & Budget Ledger
- **Payment Vouchers:** Issues Defense Finance and Accounting Service (DFAS) vouchers with ACH trace and Fedwire reference IDs.
- **Budget Appropriations:** Fiscal Year commitment, obligation, and disbursement tracking against service branch appropriation accounts (e.g., RDT&E 3600, APN 1506).

### 7. Multi-Level Command Approvals Workflow
- **Dual-Control Authorization:** Multi-stage approval pipelines for emergency requisitions, contract awards, amendments, and invoices requiring role-specific review (Procurement Manager → Finance Officer).

### 8. DCAA Compliance Audit Trail
- **Tamper-Evident Logging:** Automatically logs all state mutations with timestamps, authenticated defense user, client IP address, and an immutable **SHA-256 cryptographic checksum** verifying data integrity.
- **One-Click Export:** Comprehensive CSV export of all audit logs for external Inspector General (DoD IG) and DCAA audits.

### 9. Interactive Executive Dashboard
- **Real-Time KPIs:** Live tracking of contract ceilings, obligations, DFAS disbursements, and pending approvals.
- **Chart.js Visualizations:** Interactive breakdown of spending by FAR contract type (FFP, CPFF, T&M), financial burn rates, and Small Business / Socioeconomic set-aside quotas.

### 10. Developer REST API & Swagger UI
- Fully integrated **Django REST Framework (DRF)** endpoints with session and token authentication.
- Interactive OpenAPI 3.0 documentation served via **Swagger UI** (`/api/docs/`) and **ReDoc** (`/api/redoc/`).

---

## 👥 Role-Based Access Control (RBAC)

The application implements granular role-based security:

| Role | Username | Password | Clearance | Responsibilities |
| :--- | :--- | :--- | :--- | :--- |
| **System Administrator** | `admin` | `DefenseSecure2026!` | Top Secret / SCI | Full system configuration, user provisioning, security overrides |
| **Procurement Manager** | `proc_mgr` | `DefenseSecure2026!` | Secret | Acquisition planning, requisitions, solicitations (RFPs) |
| **Contract Manager** | `contract_mgr` | `DefenseSecure2026!` | Secret | Contract awards, CLINs, P-series modifications, PO issuance |
| **Finance Officer** | `finance_off` | `DefenseSecure2026!` | Secret | 3-way match validation, invoice approval, DFAS payment vouchers |
| **Compliance Auditor** | `auditor` | `DefenseSecure2026!` | Secret | DCAA audit logs, CPARS reviews, compliance CSV exports |
| **Defense Vendor (Apex)** | `vendor_apex` | `DefenseSecure2026!` | Secret | Proposal submissions, PO acknowledgment, invoice submission |
| **Defense Vendor (Sentinel)** | `vendor_sentinel` | `DefenseSecure2026!` | Top Secret | F-35 cyber subcontract invoices, PO tracking |

---

## 🚀 Quick Start (Local Development)

The application is pre-configured to run **out-of-the-box** using the existing virtual environment.

### 1. Activate Environment & Run Migrations
```bash
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# Run database migrations
python manage.py migrate
```

### 2. Seed Synthetic Defense Demo Data
Populate realistic synthetic contracts, vendors (Apex Defense, Sentinel Aero), CLINs, POs, and demo accounts:
```bash
python manage.py seed_defense_data
```

### 3. Start Development Server
```bash
python manage.py runserver
```
Visit the application in your browser:
- **Application Portal:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **REST API Swagger Documentation:** [http://127.0.0.1:8000/api/docs/](http://127.0.0.1:8000/api/docs/)
- **Django Administration:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## 🛢️ Running with MySQL 8.0

To run with persistent **MySQL 8.0**:

### Step 1: Create Database & User in MySQL
```sql
CREATE DATABASE contractcommand_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'contract_user'@'localhost' IDENTIFIED BY 'DefenseProcure2026!';
GRANT ALL PRIVILEGES ON contractcommand_db.* TO 'contract_user'@'localhost';
FLUSH PRIVILEGES;
```

### Step 2: Configure `.env`
Update `.env` (or copy from `.env.example`):
```ini
USE_SQLITE=False
DB_ENGINE=django.db.backends.mysql
DB_NAME=contractcommand_db
DB_USER=contract_user
DB_PASSWORD=DefenseProcure2026!
DB_HOST=127.0.0.1
DB_PORT=3306
```

### Step 3: Migrate & Seed
```bash
python manage.py migrate
python manage.py seed_defense_data
```

---

## 🐳 Running with Docker & Docker Compose

Launch the full stack (Django, Gunicorn, and MySQL 8.0) with a single command:

```bash
docker compose up -d --build
```

The container automatically:
1. Waits for MySQL 8.0 healthcheck to pass.
2. Applies all database migrations.
3. Seeds realistic synthetic defense procurement data.
4. Launches Gunicorn on port `8000`.

---

## 🧪 Automated Testing

Execute the comprehensive automated test suite (covering authentication, contract lifecycle, 3-way matching, multi-level approvals, and REST API endpoints):

```bash
python manage.py test tests -v 2
```

To run end-to-end page verification checks:
```bash
python scratch/verify_all_pages.py
```

---

## 🔄 CI/CD Automation

- **Jenkins Pipeline (`Jenkinsfile`):** 6-stage pipeline executing Checkout → Dependencies → Code Quality Check → Automated Unit Tests → Docker Image Build → Staging Deployment.
- **GitLab CI/CD (`.gitlab-ci.yml`):** Multi-stage automated testing, linting, JUnit artifact reporting, and Docker image publishing.

---

## 💡 Host Environment & Troubleshooting

- **Native Development (Recommended for local host):** If Docker is not installed on your host machine (e.g. `docker: The term 'docker' is not recognized`), the system runs natively via Python 3.12 and SQLite fallback out of the box with zero external configuration needed. Simply run `python manage.py runserver`.
- **MySQL Socket Auto-Detection:** `config/settings.py` includes automatic socket detection. If your MySQL server on port 3306 is reachable, it uses MySQL; if it is down, it safely falls back to SQLite so the application never fails on startup.
- **Docker Compose:** Requires Docker Desktop with the Linux container daemon running.

---

## 🎯 Step-by-Step Role-Based Demo Walkthrough

Try logging in as different roles to experience the role-based workflows:

1. **Procurement Manager (`proc_mgr` / `DefenseSecure2026!`):**
   - Navigate to `/procurement/requisitions/` to view and create purchase requisitions with Lines of Accounting (LOAs).
   - Review active solicitations (RFPs) at `/procurement/solicitations/` and evaluate vendor proposal bids.
2. **Contract Manager (`contract_mgr` / `DefenseSecure2026!`):**
   - Access `/contracts/` to manage active contracts (`FA8650-26-C-1042`), inspect CLINs, view obligations vs ceiling, and issue bilateral modifications.
   - Navigate to `/orders/` to view purchase orders and DD Form 250 receiving inspection reports.
3. **Finance Officer (`finance_off` / `DefenseSecure2026!`):**
   - Access `/invoices/` to review contractor invoices and run the automated **3-Way Match Verification** engine.
   - Access `/payments/` to review DFAS payment vouchers and monitor appropriation budget ledgers.
4. **Compliance Auditor (`auditor` / `DefenseSecure2026!`):**
   - Access `/audit/` to inspect immutable defense audit logs, verify SHA-256 cryptographic checksums, and export audit trails to CSV.
   - View vendor CPARS past performance evaluations at `/vendors/cpars/`.
5. **Defense Vendor (`vendor_apex` / `DefenseSecure2026!`):**
   - Experience vendor multi-tenant isolation: Apex Defense only sees their own awarded contracts, purchase orders, and submitted invoices.
   - Restricted endpoints (such as DCAA audit logs or competitor records) automatically return `403 Forbidden`.

---

## 🔒 Security & Data Notice
All data provided in this demo is **100% synthetic**. No real government credentials, classified documents, or proprietary defense data are contained within this repository.

