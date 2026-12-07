# SBP Africa Financial Management System (SBP-FMS)
## Standard Operating Procedures (SOP)

**Document Version:** 4.0.0  
**Effective Date:** December 2026  
**System Target:** SBP Africa Group Multi-Country Financial Management Platform  
**Operational Scope:** Ghana (`GH`), Nigeria (`NG`), Kenya (`KE`), and Francophone West Africa / UEMOA (`CI`, `BF`, `SN`)

---

## Table of Contents
1. [System Overview & Operating Principles](#1-system-overview--operating-principles)
2. [Roles, Responsibilities & Segregation of Duties](#2-roles-responsibilities--segregation-of-duties)
3. [Standard Operational Procedures (SOPs)](#3-standard-operational-procedures-sops)
   - [SOP-01: Tenant Onboarding, RBAC & Subscription Billing](#sop-01-tenant-onboarding-rbac--subscription-billing)
   - [SOP-02: Chart of Accounts (COA) & General Ledger Management](#sop-02-chart-of-accounts-coa--general-ledger-management)
   - [SOP-03: Accounts Receivable (AR), Client Billing & Invoice Rendering](#sop-03-accounts-receivable-ar-client-billing--invoice-rendering)
   - [SOP-04: Commercial & Tax Invoicing, Ghana Statutory Tax & Excel Bulk Import/Export](#sop-04-commercial--tax-invoicing-ghana-statutory-tax--excel-bulk-importexport)
   - [SOP-05: Accounts Payable (AP) & Supplier Disbursements](#sop-05-accounts-payable-ap--supplier-disbursements)
   - [SOP-06: Payroll Escrow & Workforce Disbursements](#sop-06-payroll-escrow--workforce-disbursements)
   - [SOP-07: Treasury, Bank Accounts & Reconciliation](#sop-07-treasury-bank-accounts--reconciliation)
   - [SOP-08: Fixed Assets & Depreciation Management](#sop-08-fixed-assets--depreciation-management)
   - [SOP-09: Tax Withholding & Statutory Filings](#sop-09-tax-withholding--statutory-filings)
   - [SOP-10: Multi-Entity Consolidation & Currency Translation](#sop-10-multi-entity-consolidation--currency-translation)
   - [SOP-11: Budgeting & Contract Lifecycle Management](#sop-11-budgeting--contract-lifecycle-management)
   - [SOP-12: Period-End Closing & Fiscal Year Closeout](#sop-12-period-end-closing--fiscal-year-closeout)
4. [How to Use the System](#4-how-to-use-the-system)
   - [4.1 Executive Admin Dashboard (Jazzmin UI)](#41-executive-admin-dashboard-jazzmin-ui)
   - [4.2 Interactive REST API, Auth & Swagger UI](#42-interactive-rest-api-auth--swagger-ui)
   - [4.3 Frontend Web Application & Integration Guides](#43-frontend-web-application--integration-guides)
5. [Audit Trails, Security & Incident Handling](#5-audit-trails-security--incident-handling)

---

## 1. System Overview & Operating Principles

The **SBP Africa Financial Management System (SBP-FMS)** is a cloud-based financial accounting, payroll escrow, and multi-entity consolidation platform. SBP-FMS serves as the central financial ledger and reporting hub for SBP Africa Group's workforce management and Employer of Record (EOR) operations across Sub-Saharan Africa.

### Fundamental Operating Invariants
1. **Double-Entry Bookkeeping:** Every transaction posted to the General Ledger must strictly satisfy:
   $$\sum \text{Debits} = \sum \text{Credits}$$
2. **Immutability of Posted Records:** Once a Journal Entry, Approved Invoice, or Disbursed Payroll Batch is finalized, it **cannot be updated or deleted**. Correction requires an explicit, audited Reversal or Credit/Debit Note.
3. **Escrow Solvency Rule:** Payroll disbursements can never exceed verified, cleared client escrow deposits.
4. **Multi-Tenant Isolation:** Transactions belonging to one tenant organization or subsidiary are strictly isolated by `organization_id` and country partition.

---

## 2. Roles, Responsibilities & Segregation of Duties

To safeguard company assets and comply with IFRS and local regulatory audits, SBP-FMS enforces strict **Segregation of Duties (Maker-Checker model)**:

| Role Title | System Role Code | Primary Responsibilities | Prohibited Actions |
| :--- | :--- | :--- | :--- |
| **Super Admin** | `SUPER_ADMIN` | Platform configuration, multi-tenant directory (`organizations:list`, `organizations:manage`), subscription plans, emergency bypass. | Regular operational journal posting. |
| **Organization Owner** | `ORGANIZATION_OWNER` | Full business & accounting suite scoped to their own tenant (`organization:settings`, `organization:profile`), team invitations, Paystack billing. | Cannot view platform-wide organization directory, superadmin logs, or other tenants' data. |
| **Finance Manager** | `FINANCE_MANAGER` | Final approvals for payment vouchers, commercial invoices, payroll releases, manual journals over limit, and period closes. | Cannot initiate payments or create journals/invoices they approve. |
| **Chief Accountant** | `CHIEF_ACCOUNTANT` | General Ledger oversight, Chart of Accounts maintenance, Trial Balance review, year-end closing. | Direct bank disbursement execution. |
| **AR Officer** | `AR_OFFICER` | Client invoicing, Excel bulk invoice import/export, contract milestone billing, receipt allocation, debtor collection tracking. | Cannot modify supplier bank details or post vendor bills. |
| **AP Officer** | `AP_OFFICER` | Supplier verification, bill capture, 3-way matching, payment voucher preparation. | Cannot approve payment vouchers or release bank funds. |
| **Payroll Accountant** | `PAYROLL_ACCOUNTANT`| Gross-to-net payroll batch generation, statutory deduction calculations, payslip issuance. | Cannot disburse escrow funds directly. |
| **Treasury Officer** | `TREASURY_OFFICER` | Bank statement reconciliation, daily liquidity tracking, FX spot rate capture, payment execution. | Cannot create AP invoices or approve unverified vouchers. |
| **Internal Auditor** | `INTERNAL_AUDITOR` | System-wide audit inspection, compliance verification, forensic audit log analysis. | **Strictly Read-Only**; cannot post, edit, or approve anything. |
| **Country Accountant**| `COUNTRY_ACCOUNTANT`| Day-to-day transaction recording strictly scoped to their assigned operating country (`GH`, `NG`, `KE`, etc.). | Cannot view or access transactions outside their country. |

> [!IMPORTANT]
> **Segregation of Duties & Tenant Isolation:** The person who initiates (`created_by`) an invoice, payment voucher, or journal entry is programmatically blocked from approving (`approved_by`) that same record. All domain models inherit from `TenantModel` and are strictly isolated by `organization_id` and tenant-scoped caches.

---

## 3. Standard Operational Procedures (SOPs)

### SOP-01: Tenant Onboarding, RBAC & Subscription Billing
* **Actor:** Super Admin / System Administrator / Organization Owner
* **Frequency:** As new subsidiaries or B2B SaaS clients join the platform.

```mermaid
flowchart TD
    A[Start Onboarding] --> B[Create Organization or Self-Signup]
    B --> C[Assign Base Currency & Country]
    C --> D[Assign ORGANIZATION_OWNER Role & Plan]
    D --> E[Seed Default Chart of Accounts & Templates]
    E --> F[Paystack Subscription / Trial Guard]
    F --> G[Invite Team & Assign Functional Roles]
    G --> H[Onboarding Complete]
```

1. **Create or Sign Up Organization:**
   - Via Admin (`Admin > Organizations > Add Organization`) or public signup (`POST /api/v1/organizations/public/signup/`).
   - Specify `Name`, `Slug`, `Country` (`GH`, `KE`, `NG`, etc.), `Base Currency` (`GHS`, `KES`, `NGN`, `USD`), and `Is In-House`.
2. **Role & Tenant Isolation:**
   - The creating/invited owner is automatically assigned the `ORGANIZATION_OWNER` role (full business permissions within their tenant, strictly isolated from platform-wide `organizations:list`/`organizations:manage` directories).
   - Legacy or seeded records without an `organization` are bound via `python manage.py backfill_tenants`.
3. **Subscription Billing & Paystack Guard:**
   - Tenants are assigned a plan (`TRIAL`, `STARTER`, `GROWTH`, `ENTERPRISE`).
   - When a trial or paid subscription expires, non-billing API mutations return **`402 Payment Required`** until renewed via Paystack (`/api/v1/organizations/billing/...`).
4. **Verification:** Confirm that default system accounts and default Excel import templates are initialized for the organization.

---

### SOP-02: Chart of Accounts (COA) & General Ledger Management
* **Actor:** Chief Accountant (Initiator) / Finance Manager (Approver)
* **Frequency:** Ongoing setup, bulk Excel imports, and month-end journal entries.

#### Account Coding Structure
* `1000 - 1999`: **Assets** (Current, Non-Current, Bank, `1100-AR-GH` Accounts Receivable)
* `2000 - 2999`: **Liabilities** (Current, Accounts Payable, Accruals, `2020-TAX-PAYABLE-GH` Tax Liabilities)
* `3000 - 3999`: **Equity** (Share Capital, Retained Earnings, Currency Translation Reserve)
* `4000 - 4999`: **Revenue** (`4010-REVENUE-GH` Service & Outsourcing Revenue, `4015` Manpower & HR Outsourcing Revenue, `4020-SHUTTLE-REVENUE-GH` Bus Shuttle & Transport Revenue, `4090-SALES-RETURNS-GH` Sales Returns & Allowances)
* `5000 - 5999`: **Cost of Sales / Direct Workforce Costs** (Direct Salaries, Statutory Social Security)
* `6000 - 7999`: **Operating Expenses** (Rent, Utilities, IT, Depreciation)

#### Creating or Bulk-Importing Journal Entries & COA
1. **Manual Journal Entry:**
   - Navigate to `Admin > General Ledger > Journal Entries` or call `POST /api/v1/ledger/admin/journal-entries/`.
   - Specify `Entry Number`, `Date`, `Fiscal Year`, `Accounting Period`, and balanced Debit/Credit lines ($\sum \text{Debits} = \sum \text{Credits}$).
   - **Finance Manager** reviews and posts (`POST .../post/`), locking the entry and invalidating Trial Balance caches.
2. **Customizable Bulk Excel Import (COA, Journal Entries, Clients, Suppliers, Assets, Billable Items):**
   - Configure custom column headers under `/api/v1/common/imports/templates/`.
   - Download `.xlsx` template → Upload for dry-run validation (`POST /api/v1/common/imports/preview/`) → Commit atomically (`POST /api/v1/common/imports/commit/`).

---

### SOP-03: Accounts Receivable (AR), Client Billing & Invoice Rendering
* **Actor:** Accounts Receivable Officer
* **Frequency:** Monthly billing cycles or per contract milestone.

1. **Client Master & Dynamic Field Builder:**
   - Maintain customer profiles (`CLI-xxx`), billing currency, and payment terms in `Receivables > Clients` (supports bulk Excel import).
   - Configure custom client invoice fields and industry presets via `/api/v1/receivables/admin/custom-fields/`.
2. **Invoice Rendering & Company Branding:**
   - Render printable/PDF invoice payloads via `GET /api/v1/receivables/admin/invoices/{id}/render/` or `GET /api/v1/invoicing/invoices/{id}/render/`.
   - Pulls `CompanyProfile` (`company_name`, `business_address`, `telephone`, `email`, `tax_identification_number`) and active `BankAccount` (`swift_code`, account number, branch) automatically.
3. **Payment Receipt Allocation:**
   - When client payment is received via bank transfer, record a Receipt (`/api/v1/receivables/admin/receipts/`) and match against open invoice(s).
   - System marks invoice `PAID` or `PARTIALLY_PAID` and credits `1100-AR-GH`.

---

### SOP-04: Commercial & Tax Invoicing, Ghana Statutory Tax & Excel Bulk Import/Export
* **Actor:** AR Officer (Creator) & Finance Manager (Approver)
* **Frequency:** Monthly client billing (`INCOME_2025.xlsx` workflow), recurring schedules, and credit/debit notes.

```mermaid
flowchart LR
    A[Create / Excel Import Invoice] --> B[HR_COST: Exempt 0%]
    A --> C[SERVICE_FEE / BUS_SHUTTLE: VAT_STANDARD]
    C --> D[Ghana Tax Cascade: NHIL 2.5% + GETFund 2.5% + COVID 1% -> CBV -> VAT 15%]
    B & D --> E[Finance Manager Approves Invoice]
    E --> F[GL Posting: Dr 1100-AR-GH / Cr 4010 & 4020 Revenue / Cr 2020 Tax]
```

#### 1. Dynamic Categories, Templates & Recurring Schedules
* **Categories (`/api/v1/invoicing/categories/`):** Map invoice categories to specific Revenue GL accounts (e.g., Manpower Outsourcing, Bus Shuttle).
* **Template Builder (`/api/v1/invoicing/templates/`):** Define reusable header/line custom fields (e.g., `no_of_employees`, `site_name`) and layout styles.
* **Recurring Schedules (`/api/v1/invoicing/schedules/`):** Automate monthly invoice generation on configured intervals.

#### 2. Revenue Recognition & Ghana GRA Tax Engine
When an invoice is **Approved** (`POST /api/v1/invoicing/invoices/{id}/approve/`):
* **Tax Calculation (`VAT_STANDARD` lines):**
  - **NHIL:** $2.5\%$ of base
  - **GETFund:** $2.5\%$ of base
  - **COVID-19 Health Recovery Levy:** $1.0\%$ of base (enabled by default for `GH` organizations)
  - **Chargeable Base Value (CBV):** $\text{Base} + \text{NHIL} + \text{GETFund} + \text{COVID}$
  - **VAT:** $15.0\%$ of $\text{CBV}$
* **Line-Type Revenue Splitting in General Ledger:**
  - **Debit:** `1100-AR-GH` (Accounts Receivable) = Full `total_amount`
  - **Credit:** `4010-REVENUE-GH` (or category income account) = `HR_COST` + `SERVICE_FEE` subtotal
  - **Credit:** `4020-SHUTTLE-REVENUE-GH` (Bus Shuttle & Transport Revenue) = `BUS_SHUTTLE` line subtotal
  - **Credit:** `2020-TAX-PAYABLE-GH` = Total indirect taxes
* **Credit Notes & Reversals:** Issuing/approving a Credit Note or reversing an invoice posts to `4090-SALES-RETURNS-GH`.

#### 3. Customizable Excel Header Setup, Bulk Upload & Export
* **Default Template (`INCOME_2025.xlsx` Standard):**
  - Pre-configured with columns: `S/N`, `MONTH`, `ISSUANCE DATE`, `CLIENT'S NAME`, `INVOICE NO`, `NO. OF EE`, `HR COST`, `SERVICE CHARGE`, `7.5%WHT`, `NET`, `GETFUND (2.5)`, `NHIL (2.5%)`, `COVID (1%)`, `CBV`, `VAT (15%)`, `SUB TOTAL`, `TOTAL`, `(HR +ADMIN)-WHT`, `(HR + ADMIN)`, `STATUS`.
  - Users can rename, reorder, remove optional columns, or add custom columns via `/api/v1/invoicing/excel/templates/` (or reset to default via `POST .../reset-default/`).
* **Smart Parsing & Wide-Row Expansion (`POST /api/v1/invoicing/excel/preview/` → `commit/`):**
  - **Smart Header Detection:** Automatically skips Row 1/2 title & group banners (e.g., `HR AND ADMIN COST FOR MAY 2025`) to locate the real header row.
  - **Summary Row Filtering:** Automatically ignores trailing `0` rows, monthly total rows, and `SUMMARY` blocks (`VAT`, `LEVY`, `PAYE`, `WHT`, `TOTAL`).
  - **Wide-Row Auto-Expansion:** A single row containing both `HR COST` and `SERVICE CHARGE` is automatically expanded into:
    1. `HR_COST` line (`EXEMPT` from indirect tax)
    2. `SERVICE_FEE` line (`VAT_STANDARD`, or `BUS_SHUTTLE` → `4020-SHUTTLE-REVENUE-GH` when `HR COST = 0` and client name includes `BUS`/`SHUTTLE`).
    - Missing `Due Date` defaults to `Issuance Date + 30 days`.
* **Excel Export (`GET /api/v1/invoicing/invoices/export/`):** Exports filtered invoices into a styled `.xlsx` workbook matching the active template's custom column headers.

---

### SOP-05: Accounts Payable (AP) & Supplier Disbursements
* **Actor:** Accounts Payable Officer (Maker) & Finance Manager (Checker)
* **Frequency:** Daily / Weekly payment batches.

```mermaid
flowchart LR
    A[Supplier Invoice Received] --> B[Record Purchase Bill]
    B --> C[3-Way Match: PO vs Bill vs Delivery]
    C --> D[Generate Payment Voucher]
    D --> E{Finance Manager Approval}
    E -->|Approved| F[Treasury Disburses via Bank]
    E -->|Rejected| G[Return to AP for Correction]
    F --> H[GL Closes AP Balance]
```

1. **Bill Capture:** Record supplier bill under `Accounts Payable > Supplier Invoices` (or bulk import suppliers via `/api/v1/common/imports/`). Enter vendor invoice reference, tax identification, and line items.
2. **3-Way Matching:** Attach Purchase Order reference and receiving documentation.
3. **Payment Voucher Preparation:**
   - AP Officer creates a `Payment Voucher` for due invoices.
   - Verifies withholding tax (WHT) deductions applicable to supplier services.
4. **Approval & Payment:**
   - Finance Manager reviews bank beneficiary details and approves voucher.
   - Treasury Officer initiates bank transfer and marks voucher `DISBURSED`.
   - Automated GL Posting:
     - **Debit:** Accounts Payable (`2000`)
     - **Credit:** Withholding Tax Payable (`2250`)
     - **Credit:** Bank Operating Account (`1010`)

---

### SOP-06: Payroll Escrow & Workforce Disbursements
* **Actor:** Payroll Accountant & Treasury Officer
* **Frequency:** Monthly payroll runs (20th–28th of each month).

> [!CAUTION]
> **Zero-Unfunded-Disbursement Policy:** Never release payroll without verified client escrow deposits in the designated escrow account.

1. **Client Escrow Funding Verification:**
   - Query client escrow balance under `Payroll Escrow > Escrow Accounts`.
   - Confirm deposit receipt: Client gross invoice + statutory obligations + management fee must be cleared in the bank.
2. **Generate Payroll Batch:**
   - Navigate to `Payroll Batches > Create Batch`.
   - Select Country (`GH`, `KE`, `NG`, `CI`), Operating Period, and Client Entity.
   - Compute gross earnings, statutory social security (e.g., SSNIT in Ghana, NSSF in Kenya), PAYE income tax, and net pay.
3. **Internal Review:** Verify totals against statutory country rate tables.
4. **Approval & Release:**
   - Finance Manager approves the payroll batch.
   - Treasury Officer initiates batch mobile money / bank payments to workforce.
   - Escrow ledger balance automatically deducts the net wages and statutory allocations.

---

### SOP-07: Treasury, Bank Accounts & Reconciliation
* **Actor:** Treasury Officer
* **Frequency:** Daily cash monitoring, Weekly/Monthly formal reconciliation.

1. **Bank Statement Import:**
   - Upload official bank statements (CSV or MT940 format) under `Treasury > Bank Statements`.
2. **Automated & Manual Matching:**
   - System runs fuzzy matching between bank transaction rows and recorded receipts/vouchers.
   - For unmatched bank fees or interest, record manual balancing transactions directly.
3. **Reconciliation Sign-Off:**
   - Compare Bank Balance vs General Ledger Book Balance:
     $$\text{Bank Statement Balance} \pm \text{Outstanding Checks/Deposits} = \text{GL Cash Account Balance}$$
   - Confirm variance is `0.00` and generate the signed **Bank Reconciliation Statement**.
4. **90-Day Cash Flow Forecasting:**
   - Review `/api/v1/treasury/public/forecast/` weekly to alert executive management of upcoming liquidity shortfalls across currency tiers.

---

### SOP-08: Fixed Assets & Depreciation Management
* **Actor:** Chief Accountant
* **Frequency:** Monthly on the 28th.

1. **Capitalization:** Record newly acquired equipment/vehicles under `Assets > Fixed Assets` (or bulk import via `/api/v1/common/imports/`).
   - Enter Asset Code, Serial Number, Useful Life (months), Salvage Value, and Depreciation Method (`STRAIGHT_LINE` or `REDUCING_BALANCE`).
2. **Monthly Depreciation Run:**
   - Trigger the automated depreciation engine (`Run Monthly Depreciation`).
   - The system calculates monthly expense and automatically posts:
     - **Debit:** Depreciation Expense (`6500`)
     - **Credit:** Accumulated Depreciation (`1590`)
3. **Disposal or Impairment:**
   - When an asset is sold, scrapped, or impaired, record disposal proceeds to calculate and post Gain/Loss on Disposal.

---

### SOP-09: Tax Withholding & Statutory Filings
* **Actor:** Country Accountant & Finance Manager
* **Frequency:** Monthly (by statutory deadline, e.g., 15th of following month).

1. **Generate Tax Schedule:**
   - Under `Taxation > Tax Returns`, select country tax jurisdiction and period.
   - Extract Value Added Tax (VAT), NHIL, GETFund, COVID-19 Health Recovery Levy outputs/inputs, and Withholding Tax (WHT — e.g., $7.5\%$ on services in Ghana) deducted at source.
2. **Statutory Filing & Remittance:**
   - Prepare local tax authority filing documents (e.g., GRA in Ghana, KRA iTax in Kenya, FIRS in Nigeria).
   - Generate Payment Voucher for the tax authority and execute remittance before deadline to prevent penalties.
3. **Issue WHT Certificates:**
   - Issue automated WHT deduction certificates to vendors from the system.

---

### SOP-10: Multi-Entity Consolidation & Currency Translation
* **Actor:** Group Finance Manager
* **Frequency:** Monthly and Quarterly Group Reporting.

1. **Verify Subsidiary Trial Balances:** Ensure all local operating subsidiaries have closed their individual monthly books.
2. **Inter-Company Eliminations:**
   - Record inter-company loan repayments, management fee charges, and cross-border invoicing under `Consolidation > Intercompany Eliminations`.
   - System cancels matching debit/credit entries to prevent double-counting.
3. **Foreign Exchange Translation (IAS 21):**
   - Configure month-end closing spot rates and average monthly rates under `Consolidation > FX Rates`.
   - Non-USD subsidiary assets and liabilities are translated at closing rate; income statements translated at average rate.
   - Translation differences are routed to the **Foreign Currency Translation Reserve (FCTR)** in Equity.
4. **Generate Group Financials:** Produce Consolidated Balance Sheet, Income Statement, and Cash Flow Statement.

---

### SOP-11: Budgeting & Contract Lifecycle Management
* **Actor:** Finance Manager / Chief Accountant / Operations Lead
* **Frequency:** Annual budget setup, monthly variance reviews, and ongoing contract tracking.

1. **Department & Cost-Centre Budgeting (`/api/v1/budgeting/...`):**
   - Create fiscal-year budgets broken down by Cost Centre, Department, and GL Account.
   - Track real-time **Budget vs. Actual** variance against posted `JournalLine` activity.
2. **Client & Vendor Contracts (`/api/v1/contracts/...`):**
   - Register master service agreements (MSAs), billing milestones, management fee percentages, and renewal dates.
   - Link contracts to recurring invoicing schedules for automated monthly billing.

---

### SOP-12: Period-End Closing & Fiscal Year Closeout
* **Actor:** Chief Accountant & Finance Manager
* **Frequency:** Monthly cut-off and Annual Year-End.

1. **Closing Checklist:**
   - [ ] All bank reconciliations complete with zero unresolved variance.
   - [ ] All supplier bills entered and approved.
   - [ ] Client invoicing complete for all billable contracts (including `INCOME_2025` Excel uploads approved to GL).
   - [ ] Payroll batches disbursed and tax accruals posted.
   - [ ] Monthly fixed asset depreciation executed.
2. **Lock Period:** Under `Ledger > Accounting Periods`, update status to `CLOSED`.
   - Once `CLOSED`, no user can post backdated journals into this period without Super Admin unlock.
3. **Year-End P&L Net Out:** At the end of Period 12, the system runs the Year-End Close service:
   - Summarizes all Revenue (`4xxx`) and Expense (`5xxx-7xxx`) balances to zero.
   - Transfers net profit/loss into `3200 - Retained Earnings`.

---

## 4. How to Use the System

### 4.1 Executive Admin Dashboard (Jazzmin UI)
* **Access URL:** `https://fms.sbpafrica.group/admin/`
* **Intended For:** Super Admins, Finance Managers, Chief Accountants, Auditors, and Operations Staff.

1. **Logging In:**
   - Navigate to `/admin/login/`.
   - Enter your corporate email and secure password.
2. **Dashboard Overview:**
   - **Executive Header:** Displays system health, live telemetry, and direct links to API documentation.
   - **KPI Metric Cards:** Instant real-time counts of Total Active Tenants, Platform Users, Active Subscription Plans, and Engine Status.
   - **Interactive Visualizations:**
     - *Tenants by Plan Tier:* Doughnut chart showing distribution across trial, paid, and exempt subsidiaries.
     - *Platform Growth Trends:* Growth curves of tenant and user onboarding over the past 6 months.
     - *Financial Domain Modules:* Volume metrics across all 12 core financial apps.
   - **Sidebar Navigation:** Access all 12 domain apps grouped logically (User Management, Organizations, General Ledger, Accounts Receivable, Commercial Invoicing, Accounts Payable, Payroll Escrow, Treasury, Taxation, Assets, Consolidation, Budgeting, Contracts).
3. **Filtering & Searching:**
   - Every model list page includes breadcrumb search bars, date range filters, country dropdowns, and status filters.

---

### 4.2 Interactive REST API, Auth & Swagger UI
* **Swagger UI:** `https://fms.sbpafrica.group/api/docs/`
* **ReDoc UI:** `https://fms.sbpafrica.group/api/redoc/`
* **Raw Schema:** `https://fms.sbpafrica.group/api/schema/`
* **Intended For:** Frontend engineers, third-party banking integrations, and automation scripts.

1. **Authentication & Password Management:**
   - Login: `POST /api/v1/users/public/login/` → receives JWT `access` and `refresh` tokens.
   - Change Password: `POST /api/v1/users/me/change-password/` (authenticated).
   - Forgot / Reset Password: `POST /api/v1/users/public/forgot-password/` → `POST /api/v1/users/public/reset-password-confirm/`.
2. **Authorizing & Tenant Context:**
   - Click **Authorize** in Swagger UI and enter `Bearer <your_access_token>`.
   - Multi-tenant requests automatically scope to the user's active organization (or `X-Organization-ID` header for `SUPER_ADMIN`).
3. **Idempotency Keys:**
   - For financial mutation endpoints (`POST /api/v1/ledger/...`, `POST /api/v1/payables/...`), supply:
     `X-Idempotency-Key: <unique-uuid>`
   - Prevents duplicate debit/credit postings on network retries.

---

### 4.3 Frontend Web Application & Integration Guides
* **Development URL:** `http://localhost:3000` or `http://localhost:3001`
* **Production URL:** `https://fms.sbpafrica.group/app/`
* **Intended For:** Organization Owners, accounting staff, and frontend engineers.

1. Fully decoupled React / Next.js single-page application communicating over `/api/v1/*`.
2. Automatically sends JWT tokens in `Authorization`, handles silent refresh, and intercepts `402 Payment Required` to route to Paystack subscription checkout.
3. **Technical Integration Documentation (in `docs/`):**
   - [Frontend System Integration Master Guide](docs/FRONTEND_SYSTEM_INTEGRATION_MASTER_GUIDE.md) — complete 12-module endpoint directory & global auth/RBAC/billing rules.
   - [Frontend Invoicing Integration Guide](docs/FRONTEND_INVOICING_INTEGRATION_GUIDE.md) — invoicing, Ghana tax cascade, and rendering specs.
   - [Frontend Invoicing Excel Guide](docs/FRONTEND_INVOICING_EXCEL_GUIDE.md) — customizable Excel header setup, `INCOME_2025.xlsx` upload preview/commit, and export.

---

## 5. Audit Trails, Security & Incident Handling

### Audit Logs
* Every mutation (create, edit, delete, approve, reverse) automatically generates an unalterable `AuditLog` entry in the database.
* Audit records log:
  - Timestamp (UTC)
  - User ID and Email
  - IP Address and User-Agent
  - Entity Name & Primary Key
  - Action Type (`CREATE`, `UPDATE`, `DELETE`, `APPROVE`)
  - Full before-and-after JSON delta payloads.

### Incident Handling & Security Procedures
1. **Compromised Credentials:**
   - Super Admin immediately deactivates the user under `Admin > Users > [Target User] > Uncheck Is Active`.
   - Blacklist all active JWT refresh tokens.
2. **Posting Error Correction:**
   - Never attempt raw database edits.
   - Record a formal **Reversal Journal Entry** referencing the original transaction ID with approval from the Finance Manager.
3. **System Health & Monitoring:**
   - Health check endpoint: `https://fms.sbpafrica.group/health/`
   - Monitors Database connectivity, Redis Cache ping, and Celery worker heartbeats.

---
*End of Standard Operating Procedures.*
