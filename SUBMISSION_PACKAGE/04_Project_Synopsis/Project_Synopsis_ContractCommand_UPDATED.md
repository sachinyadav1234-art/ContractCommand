# PROJECT SYNOPSIS: ContractCommand — Defense Contract & Procurement Management System

**GitHub Repository:** [https://github.com/sachinyadav1234-art/ContractCommand](https://github.com/sachinyadav1234-art/ContractCommand)

---

## 1. Project Title & Repository Information

Project Title: ContractCommand — Defense Contract & Procurement Management System
Domain: Defense Acquisition, Federal Contracting (FAR/DFARS), FinTech & Compliance Auditing
Submitted By: Sachin Yadav
GitHub Repository URL: https://github.com/sachinyadav1234-art/ContractCommand
Source Files Included: 159 source files across 12 Django domain modules
Dataset & Schema Scope: 24 database tables (317 documented columns)

## 2. Abstract / Executive Summary

ContractCommand is an enterprise web application engineered to manage the complete lifecycle of defense procurement and military contracting in alignment with the Federal Acquisition Regulation (FAR), Defense Federal Acquisition Regulation Supplement (DFARS), the Prompt Payment Act (5 CFR 1315), and Defense Contract Audit Agency (DCAA) standards. Built with Python 3.12, Django 5.1, Django REST Framework, MySQL 8.0 (with automated SQLite fallback), Bootstrap 5.3, and Chart.js, the platform replaces manual paper workflows (DoD Form 9 requisitions, DD Form 250 receiving inspection certificates) with automated validation, dual-control approvals, an Automated 3-Way Matching Engine, DFAS payment vouchers, and a tamper-evident SHA-256 cryptographic audit trail.

## 3. Problem Statement

Legacy defense acquisition and government contracting environments suffer from fragmented data silos, paper-based material receiving (DD Form 250), slow multi-tier approval routing, high exposure to contractor overbilling or rate discrepancies, and non-repudiation gaps during DCAA financial audits. Without automated triangulation between Purchase Orders, physical receiving acceptance, and obligated contract ceilings, agencies risk improper payments and statutory compliance violations.

## 4. Objectives

1. Digitize the end-to-end defense procurement lifecycle from Purchase Requisition and Competitive Solicitation (RFP) to Contract Award, Purchase Order issuance, and DFAS disbursement.
2. Enforce strict Role-Based Access Control (RBAC) across 6 roles (Admin, Procurement Manager, Contract Manager, Finance Officer, Compliance Auditor, and Defense Vendor) with clearance labels and multi-tenant vendor data isolation.
3. Implement an Automated 3-Way Matching Engine reconciling Invoices, Purchase Orders, DD Form 250 Inspection Reports, and remaining contract obligated funding before payment authorization.
4. Maintain a tamper-evident DCAA Audit Trail using SHA-256 cryptographic checksums with 1-click CSV export.
5. Provide an interactive Command Dashboard (Chart.js) and OpenAPI 3.0 REST APIs (Swagger UI / ReDoc).

## 5. Methodology, System Architecture & Technology Stack

Architecture: Modular 12-app Django architecture (`accounts`, `vendors`, `procurement`, `contracts`, `orders`, `invoices`, `payments`, `approvals`, `notifications`, `audit`, `reports`, `api`) following MVT + REST API patterns.
Backend: Python 3.12.10, Django 5.1.15, Django REST Framework 3.17, drf-spectacular (OpenAPI 3.0).
Database: MySQL 8.0 (PyMySQL) with automatic non-blocking TCP socket fallback to SQLite (`db.sqlite3`).
Frontend: HTML5, CSS3 (`static/css/defense.css`), JavaScript, Bootstrap 5.3.3, FontAwesome 6, Chart.js.
DevOps & CI/CD: Dockerfile, docker-compose.yml (Django + Gunicorn + MySQL 8.0), 6-stage Jenkinsfile, .gitlab-ci.yml.

## 6. Core Algorithms & Compliance Controls

A. Automated 3-Way Matching Engine (`apps/invoices/models.py`): Deterministically verifies that billed invoice quantity <= DD Form 250 accepted quantity, billed unit price <= Purchase Order authorized rate, and invoice total <= remaining unpaid contract obligation. Clean matches transition to MATCHED_VALID; discrepancies trigger VARIANCE_DETECTED and halt payment.
B. Tamper-Evident DCAA Audit Checksum (`apps/audit/models.py`): Every state mutation logs user, action, timestamp, client IP, and state diff, sealed with `SHA-256(user_id|action|entity_type|entity_id|timestamp|changes)`.

## 7. Dataset & Data Dictionary Overview

The submission includes synthetic defense procurement datasets exported as CSV files across 24 tables (317 fields documented in `data_dictionary_UPDATED.csv` and `DATA_DICTIONARY_UPDATED.md`): synthetic defense primes (Apex Defense Systems CAGE 1A2B3, Sentinel Aerospace CAGE 7X8Y9), contracts (`FA8650-26-C-1042`, `N00019-26-C-0089`), CLINs, P-series modifications, requisitions, POs, DD Form 250 inspection reports, matched and variance-flagged invoices, DFAS payment vouchers, military budget appropriations (RDT&E 3600, APN 1506), and DCAA audit logs.

## 8. Verification & Testing Results

1. Automated Django Test Suite: 16 / 16 unit and integration tests passed (`python manage.py test tests -v 2`), covering authentication, RBAC, contract lifecycle calculations, 3-way match pass/variance paths, multi-step approval advancement/rejection, and OpenAPI/DRF endpoints.
2. End-to-End Verification: All 20+ web routes, form submissions, CSV exports, and multi-tenant vendor isolation checks (403 Forbidden enforcement) verified against the live local server.

## 9. Expected Outcomes & Future Scope

Outcomes: Eliminates paper bottlenecks, blocks overbilling prior to disbursement, enforces separation of duties, and ensures continuous audit readiness.
Future Scope: AI-assisted Statement of Work (SOW) evaluation, mobile barcode scanning for depot DD Form 250 receiving, and distributed ledger anchoring for inter-agency transfers.

## 10. References & Repository Links

1. Project GitHub Repository: https://github.com/sachinyadav1234-art/ContractCommand
2. Federal Acquisition Regulation (FAR) — Subpart 4.16 (PIID) & Part 43 (Contract Modifications)
3. Defense Federal Acquisition Regulation Supplement (DFARS) — Appendix F (DD Form 250)
4. Prompt Payment Act (5 CFR Part 1315) & DCAA Contract Audit Manual (CAM)

