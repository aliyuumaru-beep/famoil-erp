# Implementation History
# FamOil Software Factory — Historical Timeline
# Version: 1.1 | Created: 2026-05-28 | Updated: 2026-11-25

> This document records the historical implementation timeline of the FamOil
> Software Factory. It is a record of what was done and when — not a roadmap
> for what comes next.
>
> For future priorities and implementation sequencing, see:
> `docs/roadmap/PLATFORM_ROADMAP.md`
>
> For the reasoning behind decisions, see:
> `docs/famoil_erp_template/DECISION_LOG.md`

---

## WP-GOV-01 — Governance Standards Uplift

**Branch:** feat/gov-uplift-erp-agro | **Date:** 2026-11-25

### Motivation

The Software Factory assessment (SPEC-GOV-ENF-001 / Step 2) identified five governance gaps in ERP-AGRO:
1. No AI-agent operating rules — CLAUDE.md had no §8 specifying native-first, OCA-first, test mandates or approval gates.
2. No static pre-review checker — no equivalent of FERMA's `make pre-review` gate existed, meaning Odoo 16→17 breaking patterns, inline imports, and secrets could reach G1–G3 reviewers undetected.
3. No Odoo 17 breaking-changes reference — developers had no canonical doc for the portal_my_home_entry rename, `<t t-field>` AssertionError, and `<list>` migration.
4. No unit tests for tooling — no automated validation of checker logic.
5. No hardcoded-ID guard — ISSUE-003 was fixed manually in v17.0.1.1.0 but no automated check prevents recurrence.

### Changes Made

| File | Change |
|---|---|
| `CLAUDE.md` | Added §8: 10 AI-agent operating rules (WP-GOV-01) |
| `docs/ODOO17_BREAKING_CHANGES.md` | New — 6 breaking-pattern catalogue with ERP-AGRO context |
| `scripts/pre_review_check.py` | New — 6-check static analyser for custom_addons/ |
| `scripts/tests/test_pre_review_check.py` | New — 19 unittest cases; all pass (all 6 checks covered) |
| `CHANGELOG.md` | v1.18.0 entry added |
| `docs/famoil_erp_template/DECISION_LOG.md` | DEC-017 added |
| `docs/MODULE_REGISTRY.md` | SCR-001 entry for pre_review_check.py |
| `docs/famoil_erp_template/FAMOIL_ROADMAP.md` | §12 Governance Uplift Work Items added |
| `docs/architecture/GOVERNANCE_ENGINE.md` | Pre-Review Enforcement Gate section added |

### Validation

- `python3 scripts/pre_review_check.py` → clean (exit 0) on this branch
- `python3 scripts/tests/test_pre_review_check.py` → 19/19 pass
- `gov verify` → READY (2026-11-30)

**Two-scenario coverage per check (Rule 8):**

| Check | Violation scenario (fires) | Clean scenario (no issue) |
|---|---|---|
| check_inline_imports | `def method(): import os` | `import os` at module level |
| check_create_decorator | `def create(self, vals):` with no decorator | `@api.model_create_multi` present 1–2 lines above `def create(` |
| check_acl_xml_ids | CSV row references `group_nonexistent` absent from groups.xml | CSV row references group ID present in local groups.xml |
| check_no_hardcoded_ids | `CRUDE_OIL_TANK_IDS = {141, 142}` at module scope | Runtime `env['stock.location'].search([('name', 'ilike', '...')])` |
| check_version_compat (5a) | `portal_my_home_entry` in XML | `portal_docs_entry` in XML |
| check_version_compat (5b) | `<t t-field="..."/>` | `<span t-field="..."/>` |
| check_version_compat (5c) | `<tree ...>` → advisory WARNING print (no ISSUES entry) | `<list ...>` |
| check_no_secrets | `password = 'mysecretpass'` in .py | Same pattern in `.env.example` (excluded) |

### Open Questions

| ID | Question |
|---|---|
| OQ-GOV-01 | **RESOLVED 2026-11-25.** XML comment stripping added to `check_version_compat()` via `re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)`. Test `test_commented_out_tfield_no_false_positive` confirms resolution. |
| OQ-GOV-02 | §4–§6 of ODOO17_BREAKING_CHANGES.md are manual-check only. Consider automated detection in a future pre_review_check.py extension. OPEN. |
| OQ-GOV-03 | `check_inline_imports()` `in_method` resets on any def/class boundary (indent heuristic); nested def causes premature reset. Accepted limitation for current simple module code. OPEN. |
| OQ-GOV-03b | `check_create_decorator()` lookback covers only 2 lines above `def create(` — a decorator more than 2 lines above is missed. Accepted limitation; custom modules have simple decorator usage. OPEN. |
| OQ-GOV-06 | Line numbers reported by `check_version_compat()` after comment stripping may be off by N if a multi-line comment precedes the violation. Workaround: search file for the pattern. OPEN. |
| OQ-GOV-04 | `check_acl_xml_ids()` only resolves local groups.xml refs — cross-module refs (base.group_user etc.) will fire false positives. Fix before first WP adding ACL CSV with cross-module group refs. OPEN. |
| OQ-GOV-05 | `check_no_secrets()` SECRET_PATTERN covers password/admin_passwd only; misses api_key/token/secret/private_key. Fix before any WP adding external API integrations. OPEN. |
| OQ-GOV-07 | `TestCheckNoSecrets` does not test: (a) skip_dirs exclusion of `odoo/`/`venv/`, (b) `admin_passwd` variant, (c) `.xml`/`.conf`/`.env` file types. Address before any WP changing `check_no_secrets()` or `skip_dirs`. OPEN. |
| OQ-GOV-08 | `check_version_compat()` check 5c advisory WARNING `print()` path is not asserted in unit tests. Tests confirm it does not add to ISSUES; the print itself is unverified. Accepted limitation for a non-fatal advisory path. OPEN. |
| OQ-GOV-09 | `HARDCODED_ID_PATTERN` only detects SCREAMING_SNAKE_CASE constants at module scope — mixed-case names and class-body constants evade detection. Accepted for current code base. Revisit if new modules use non-SCREAMING_SNAKE_CASE or place ID constants inside a class body. OPEN. |
| OQ-GOV-10 | `check_no_secrets()` does not scan `.yml`/`.yaml` files. If a future WP adds inline credentials to workflow YAML, they will not be detected. Accepted for current scope. Address before any WP that adds live credentials to workflow YAML. OPEN. |
| OQ-GOV-11 | `check_create_decorator()` accepts `@api.model` as a passing pattern (old Odoo 16 style). A `create()` override decorated with `@api.model` only will not be flagged. Address before any WP that adds a custom `create()` override to verify the correct Odoo 17 decorator (`@api.model_create_multi`) is used. OPEN. |

---

## Phase 1 — Foundation Infrastructure

**Completed:** 2026-05-22 | **Tag:** v0.1-alpha

### What was implemented

- Initial Odoo 17.0.1.3 Community Edition deployment on macOS
- Database `Famoil` created for FamOil FTZ (company id=2)
- Warehouse hierarchy stabilised: FamOilWH with RM Warehouse, Crude Oil Tanks,
  Refined Oil Tanks, Soapstock Tank, FG Warehouse
- Product categories configured with automated valuation (FIFO/Average)
- Manufacturing costing validated: 3-stage pipeline architecture confirmed
- Byproduct architecture documented: Crude Soya Oil (60%), Soya Cake (40%), SoapStock (5%)
- Initial backup taken: `/Users/mac/odoo_backups/famoil_20260522_1133/`
- Git repository initialised with documentation framework
- Initial reusable CSV templates created (9 templates)

### Key decisions made

- DEC-001: Odoo Community over Enterprise (cost, local capacity)
- DEC-002: Work center hourly cost for overhead allocation
- DEC-003: FIFO for finished goods, Average for raw materials
- DEC-004: Internal tank locations (not virtual) for oil storage

---

## Phase 2 — Configuration Validation and Pipeline Setup

**Completed:** 2026-05-24 | **Tag:** v1.0.0 (Phase 2 section)

### What was implemented

- Removed SoapStock from BOM 10; reassigned cost shares (Soya Cake 40%, SoapStock 0%)
- Fixed operation name typo: "Clearning" → "Cleaning" (BOM 10, operation id=6)
- Upgraded `stock_crude_oil_tank_restriction` to v17.0.1.1.0 — runtime name lookups
  replacing hardcoded IDs
- Resolved negative quant (−81 kg) in Crude Oil Tank 1 via `_update_available_quantity`
- Corrected misplaced stock across all locations (Crude Soya Oil, Refined Soya Oil, SoapStock)
- Configured 3-stage manufacturing pipeline operation types (Extraction, Refining, Packaging)
  with correct source/destination locations
- Added 6 putaway rules routing all manufacturing outputs to correct child locations
- Created and validated full Refined Soya Oil MO (135 kg, BOM 15)
- Documented Odoo 17 limitation: no per-BOM-line source location → Rank 1 approach adopted
- Added custom module `mrp_component_availability_check`

### Key decisions made

- DEC-005: Byproduct cost share strategy (SoapStock 5%, Soya Cake 35%)
- DEC-006: 3-step inbound / 3-step outbound for FamOilWH
- DEC-007: Custom module for tank restriction (no native Odoo capability)
- DEC-008: Per-component source location via Rank 1 (parent + child_of)
- DEC-009: Putaway rules for manufacturing output routing
- DEC-010: Separate operation types per manufacturing stage

---

## Phase 3 — Commercialisation Framework

**Completed:** 2026-05-24 | **Tag:** v1.0.0 (Phase 3 section)

### What was implemented

- `INDUSTRY_VARIATION_MATRIX.md` — 7 industries scored vs FamOil template
- `CLIENT_DISCOVERY_TEMPLATE.md` — 8-section discovery questionnaire
- `COMMERCIAL_GUIDE.md` (CONFIDENTIAL) — 3-tier pricing (Starter ~13d, Standard ~31d,
  Enterprise 60–120d)
- `TEMPLATE_VERSIONING.md` — naming convention, fork strategy, upgrade path
- `DATA_MIGRATION_SCAFFOLD.md` — 14-step sequence, CSV templates, SQL validation queries
- `NIGERIA_COMPLIANCE.md` — VAT 7.5%, WHT, PENCOM 18%, ITF 1%, NSITF 1%, NAFDAC, SON,
  CoA skeleton
- Framework commercialisation readiness assessed at 8.5/10
- Next deployment target identified: groundnut oil mill

---

## Phase 4 — CI/CD Governance Engine

**Completed:** 2026-05-27 | **Tags:** v1.1.0, v1.2.0-governance-foundation,
v1.3.0-offsite-backup-operational

### What was implemented

**Repository governance:**
- GitHub remote connected: `aliyuumaru-beep/famoil-erp`
- Branch protection on `main` via ruleset `MAIN_BRANCH_PROTECTION_v1`
- PR workflow enforced: squash merge, no direct pushes to main

**GitHub Actions workflows:**
- `ci_review.yml` — Claude Code AI governance review on every PR
- `doc_lint.yml` — documentation completeness check (doc-lint)
- `security_scan.yml` — secret and credential scan (secret-scan)
- `backup_check.yml` — weekly backup currency validation (Mondays 06:00 UTC)

**Backup governance:**
- `scripts/backup_famoil.sh` extended: tar.gz compression, governance bridge,
  retention dry-run reporter
- `backups/BACKUP_MANIFEST.md` created as governance bridge for `backup_check.yml`
- `.gitignore` updated: `backups/*` + `!backups/BACKUP_MANIFEST.md`
- `scripts/sync_backup_to_gdrive.sh` — rclone-based Google Drive sync
- `scripts/com.famoil.backup.daily.plist` — launchd daily backup at 02:00 AM
- `scripts/com.famoil.gdrive.sync.plist` — launchd daily sync at 03:00 AM
- `docs/deployment/MACOS_BACKUP_AUTOMATION.md` — full launchd setup guide

**Architectural foundation:**
- `docs/architecture/ARCHITECTURAL_PRINCIPLES.md` — 12-principle factory doctrine
- Rule 12 added to `docs/IMPLEMENTATION_STANDARDS.md` (Architectural Principles Compliance)
- Architectural Governance section added to `PROJECT_FACTORY_MANUAL.md`

**Governance utilities:**
- `scripts/local_secret_scan.sh` — mirrors CI security_scan.yml for local verification
- `scripts/check_claude_review_log.sh` — CI log inspector (read-only diagnostic)

---

## Post-Phase 4 — Governance Maturity

**Completed:** 2026-05-28

### What was implemented

- `docs/roadmap/PLATFORM_ROADMAP.md` — authoritative platform roadmap institutionalised
- Governance document architecture clarified:
  - `PLATFORM_ROADMAP.md` → authoritative roadmap and sequencing
  - `CLAUDE.md` → operational cockpit only (not roadmap storage)
  - `IMPLEMENTATION_HISTORY.md` → historical timeline (this document)
  - `DECISION_LOG.md` → reasoning record
- References updated in: `CLAUDE.md`, `PROJECT_FACTORY_MANUAL.md`,
  `docs/ONBOARDING_GUIDE.md`, `docs/IMPLEMENTATION_STANDARDS.md`
- Stale content resolved: remote connection status, backup currency, phase statuses

---

## Post-Phase 4 — Two-Level Roadmap Architecture

**Completed:** 2026-05-28

### What was implemented

- `docs/famoil_erp_template/FAMOIL_ROADMAP.md` integrated into full governance architecture:
  - Duplicate plain-text header removed; U+2028 LINE SEPARATOR characters replaced
  - Added to all governance document reading sequences (ONBOARDING_GUIDE, PROJECT_FACTORY_MANUAL,
    AI_ONBOARDING_V2, CLAUDE.md)
- Two-level roadmap authority established:
  - `PLATFORM_ROADMAP.md` → platform-level vision, sequencing, and commercial MVP definition
  - `FAMOIL_ROADMAP.md` → FamOil template operational state, ERP module status, phase priorities
- Stale risk resolved: `PLATFORM_ROADMAP.md` Risk 3 ("roadmap intelligence partially centralized")
  removed — now resolved by two-level roadmap architecture
- `docs/INDUSTRY_TEMPLATE_GUIDE.md` updated with expansion guard referencing PLATFORM_ROADMAP.md § 7
- All governance documents now cross-reference the correct roadmap authority for their scope

---

## Post-Phase 4 — Backup Architecture Upgrade and Restore Validation

**Completed:** 2026-05-28

### What was implemented

- Restore Drill 1 executed from `famoil_20260528_0033` (plain format):
  - Core ERP data 100% restored; critical finding: `ir_attachment` 0/875 failed
  - Root cause: circular FK between `account_move` and `ir_attachment` in plain `pg_dump -F p`
- Backup format upgraded to PostgreSQL custom format (`pg_dump -F c`):
  - `scripts/backup_famoil.sh`: dump now outputs `Famoil.dump` (6MB compressed)
  - `pg_restore --disable-triggers -j 4` resolves circular FK dependency
- `scripts/restore_famoil.sh` created: full restore + validation in one script
- Restore Drill 2 from `famoil_20260528_1814` (custom format): FULL PASS
  - `ir_attachment`: 875/875 ✓ | PDFs: 16/16 ✓ | Images: 844/844 ✓
  - PDF served via Odoo `/web/content` endpoint: HTTP 200, 47,172 bytes ✓
  - 83 modules loaded, 0 errors | RTO: 43 seconds
- `docs/BACKUP_AND_RECOVERY.md` updated to v2.0
- `docs/operations/RESTORE_DRILL.md` updated with Drill 2 full report

### Outcome

Backup system is now fully trusted. End-to-end recovery including attachment
access through the Odoo UI validated.

---

## Post-Phase 4 — Sales Workflow Maturity

**Completed:** 2026-06-04 | **Version:** v1.16.0

### What was implemented

**Customer master data:**
- 30-day credit payment term created (id=14, `nb_days=30`, `delay_type=days_after`)
- Frank Oil Distributor: Distributor NGN pricelist (5% discount, id=4) + Immediate Payment
- Sahad Oil Traders: Distributor NGN pricelist + 30-day credit + credit_limit=₦1,500,000, `use_partner_credit_limit=True`
- Reno Hotel: Default NGN pricelist + Immediate Payment
- Properties set via `res.partner.write()` in FamOil company (id=2) context

**Inventory and cost baselines:**
- FG stock initialised via `stock.quant.action_apply_inventory()`: 20 × RSO 25L, 40 × RSO 5L in FG Warehouse (location 140)
- Lot LOT-RSO25L-20260601 (id=27) created for RSO 25L batch and assigned to quant + PICK move line
- RSO 25L `standard_price=₦97,692`; RSO 5L `standard_price=₦25,385` (reverse 30% from list prices)

**Stage-specific MTO routes (manufacturing):**
- Extraction MTO (route 23, rule 46, op type 79), Refining MTO (route 26, rule 49, op type 127), Packaging MTO (route 27, rule 50, op type 128)
- All 5 FamOil manufacturing products carry both make_to_stock + make_to_order routes

**End-to-end sales validation:**
- SO S00038 / Frank Oil / 5 × RSO 25L @ ₦120,650 (5% distributor discount) = ₦603,250 + 7.5% VAT = ₦648,494
- 3-step delivery: PICK CW/PICK/00007 → PACK CW/PACK/00007 → OUT CW/OUT/00008 — all validated
- Invoice INV/2026/00006 posted; Payment PBNK1/2026/00004 (₦648,494) registered; AR cleared to ₦0
- FG stock decremented from 20 → 15 units RSO 25L ✓

**Credit limit enforcement validated:**
- `base.automation` (id=632) fires on `sale.order` state transition to `sale`
- Accumulates: `partner.credit` (outstanding invoices) + pending confirmed SOs + current SO amount
- Test B (10 units, ₦1,296,988): CONFIRMED — under ₦1.5M limit ✓
- Test A (12 units, ₦1,556,385 + ₦1.3M pending): BLOCKED — UserError with full ₦ breakdown ✓

### Key decisions made

- DEC-013: Credit limit enforcement via `base.automation` + native `credit_limit` / `use_partner_credit_limit` fields — no custom module required; re-validated as working in Odoo 17 Community
- Standard costs set as reverse-markup estimates — will be overwritten by first real MO valuation once manufacturing pipeline runs

---

## Post-Phase 4 — Manufacturing Route Architecture Remediation

**Completed:** 2026-06-01

### Incident

CW/MO/00006 was created via Replenish → Manufacturing with no BOM, no components,
and no SoyaBean consumption. 230.12 kg Crude Soya Oil entered stock at ₦0 cost.
Two additional phantom MOs (CW/MO/00007, CW/MO/00008) were also created in confirmed
state from the same replenishment session.

### Root Cause

The Manufacture route (id=9) rule 29 was hardwired to op type 24 (generic "Manufacturing").
All stage-specific BOMs require specific op types (BOM 10→79, BOM 15→127, BOMs 208/209/210→128).
When replenishment triggered op type 24, BOM lookup returned no match. MOs were created
without BOMs or components. The warehouse `manu_type_id` was set to 24 from initial setup,
never updated when stage-specific op types were created in Phase 2.

### Corrective Actions

- CW/MO/00006: inventory adjustment (move 376) removed phantom 230.12 kg — already done
  by operator before investigation. Stock corrected.
- CW/MO/00007 and CW/MO/00008: confirmed as phantom (no BOM, no components, op type 24,
  origin=Manual Replenishment). Cancelled via `action_cancel()`.

### Preventive Architecture

Three stage-specific manufacture routes created, replacing the generic Manufacture route
for all FamOil manufacturing products:

| Route | ID | Rule | Op Type | Op Type ID |
|-------|----|------|---------|------------|
| Extraction Manufacture | 20 | 43 | Extraction Manufacturing | 79 |
| Refining Manufacture   | 21 | 44 | Refining Manufacturing   | 127 |
| Packaging Manufacture  | 22 | 45 | Packaging Manufacturing  | 128 |

Product route assignments:

| Product | Route |
|---------|-------|
| Crude Soya Oil | Extraction Manufacture only |
| Refined Soya Oil | Refining Manufacture only |
| RSO 25L / 5L / 1L | Packaging Manufacture only |
| SoyaBean | Buy only |

### Validation

Replenishment test for all three stages — all passed:
- TEST A: Crude Soya Oil → op type 79 (Extraction Manufacturing), BOM 10, 1 component ✓
- TEST B: Refined Soya Oil → op type 127 (Refining Manufacturing), BOM 15, 4 components ✓
- TEST C: RSO 5L → op type 128 (Packaging Manufacturing), BOM 209, 3 components ✓

### Op Type 16 Status

Op type 16 ("Manufacturing", FamOilWH): archived — 2 lingering CHIC1 MOs cancelled, op type archived.

---

## Post-Phase 4 — Stage-Specific MTO Routes

**Completed:** 2026-06-02

### Problem

After the Route Architecture Remediation (v1.14.0), a remaining gap existed: the generic
MTO route (route 1) rule 30 still pointed to op type 24. If an inventory manager triggered
Replenish on Order (MTO) for any FamOil manufacturing product, the BOM lookup would fail
silently — the same failure mode as the CW/MO/00006 incident. This gap existed because
inventory managers can fire MTO independently of the scheduler replenishment path.

### Corrective Architecture

Three stage-specific MTO routes created — each with a manufacture rule set to
`procure_method=make_to_order` and `propagate_cancel=True`:

| Route | ID | Rule | Op Type | Op Type ID | BOM |
|-------|----|------|---------|------------|-----|
| Extraction MTO | 23 | 46 | Extraction Manufacturing | 79 | BOM 10 |
| Refining MTO   | 26 | 49 | Refining Manufacturing   | 127 | BOM 15 |
| Packaging MTO  | 27 | 50 | Packaging Manufacturing  | 128 | BOMs 208/209/210 |

Product route assignments (final state):
- Crude Soya Oil: Extraction Manufacture (id=20) + Extraction MTO (id=23)
- Refined Soya Oil: Refining Manufacture (id=21) + Refining MTO (id=26)
- RSO 25L/5L/1L: Packaging Manufacture (id=22) + Packaging MTO (id=27)

### Architecture Note

The two route types serve complementary purposes:
- **Manufacture routes (make_to_stock):** batch production runs, scheduler-driven
- **MTO routes (make_to_order):** demand-driven MOs linked to a specific SO or component
  demand from a downstream MO; cancellable if parent demand is cancelled

### Validation

BOM match verified for all 3 MTO routes:
- Extraction MTO rule 46 → op type 79 → BOM 10 ✓
- Refining MTO rule 49 → op type 127 → BOM 15 ✓
- Packaging MTO rule 50 → op type 128 → BOM 208 ✓

---

## Post-Phase 4 — Governance Synchronization and Roadmap Refresh

**Completed:** 2026-05-28 | **Tag:** v1.5.0-restore-validated (at f083a9a)

### What was implemented

- `CLAUDE.md` updated to v1.2.0:
  - Active phase updated to "Procurement Maturity & Operational Workflow Expansion"
  - RESTORE VALIDATION STATUS governance table added (Drill 2 results, RTO, PDF access)
  - Backup status updated to `famoil_20260528_1814` (custom format)
  - Stale known issue removed; off-machine sync risk added
  - Scripts count updated (4→5); workflow status corrected (pending→active)
- `docs/roadmap/PLATFORM_ROADMAP.md` updated to v1.2:
  - Phase 4 milestones: `v1.4.0-roadmap-institutionalization`, `v1.5.0-restore-validated` added
  - Restore drill marked COMPLETE in Section 7; priorities renumbered (Procurement is Priority 1)
  - Risks updated: removed stale "restore drill not yet validated"; added off-machine sync risk
  - Section 11 current focus: "restore validation" removed; procurement and workflow expansion added
- `docs/famoil_erp_template/FAMOIL_ROADMAP.md` updated to v1.1:
  - Current strategic priority updated to Procurement Maturity & Operational Workflow Expansion
  - Phase 4 block updated with restore drill outcome and milestone
  - Section 6 priority order: Procurement #1 (restore drill replaced)
  - Section 7 next phase: Procurement Maturity replaces Restore Drill
  - Risks updated: stale restore risk replaced with off-machine sync risk
- `AI_ONBOARDING_V2.txt` updated to v2.1:
  - Rule 10 updated with current active phase and restore validation status
- `docs/famoil_erp_template/DECISION_LOG.md`: DEC-011 added — backup format
  architectural decision (pg_dump -F c rationale, validation, alternatives, trade-offs,
  revisit conditions)
- `CHANGELOG.md`: v1.7.0 entry added documenting all governance sync changes

### Key decisions made

- DEC-011: Backup format upgrade from pg_dump -F p to pg_dump -F c

### Outcome

All governance documents synchronized to post-restore operational reality.
Stale "restore drill pending" references removed across all documents.
Procurement Maturity established as current Priority 1 across all authorities.

---

## Milestone — Docker Containerisation (v1.17.0, 2026-11-18)

### Context

FamOil ERP has been running exclusively on macOS (local deployment). The platform risk of machine-dependency was identified in PLATFORM_ROADMAP.md § 10. This milestone closes that risk by producing a fully portable Docker image.

### Work done

- Project onboarded to Software Factory governance pod ERP-AGRO
- DEC-014 decision recorded in DECISION_LOG.md
- `docker/` directory created with:
  - `Dockerfile` (Odoo 17 + custom_addons + OCA addons baked in)
  - `docker-compose.yml` (Odoo + PostgreSQL 16 stack)
  - `odoo.conf` (Docker-tuned)
  - `.env.example` (credential template)
  - `oca_addons/` (10 OCA web addons — self-contained build context)
- `scripts/export_for_docker.sh` — exports DB + filestore for migration
- `scripts/import_to_docker.sh` — imports into running Docker stack
- `scripts/docker_smoke_test.sh` — acceptance gate: TCP port + werkzeug log confirmation (passed 2026-11-18 09:22 UTC)
- `docs/deployment/DOCKER_MIGRATION.md` — end-to-end migration guide

### Key decisions made

- DEC-014: Docker containerisation for FamOil ERP — full image (addons baked in) over volume-mount approach

### Outcome

FamOil ERP can now be deployed on any Docker-capable host (Linux VPS, cloud VM, on-premise server) with a single `docker compose up` command after importing the data export. Addresses Platform Risk #1 (machine-tied deployment).

---

## Milestone — Procurement Traceability Validation (v1.18.0, 2026-11-30)

### Context

The `stock_landed_cost_po_check` custom module (deployed in an earlier session) gates landed cost
validation against a purchase-order-linked receipt. This milestone validates the full procurement
chain end-to-end on the live Famoil database (company FamOil FTZ, id=2) and confirms the gate
fires correctly in both directions.

### Work done

- End-to-end validation script executed against live Famoil DB (10 test scenarios)
- Validated on company FamOil FTZ (id=2) using the Odoo shell with correct company context:
  `env = env(context=dict(env.context, allowed_company_ids=[2], company_id=2))`
- SoyaBean product (lot-tracked) receipts required `stock.lot` creation + move-line assignment
  before `button_validate()`

### Test results (10/10 PASS)

| TC | Scenario | Result |
|---|---|---|
| TC-1-RFQ | RFQ created from PO | PASS |
| TC-1-PO | PO confirmed (state=purchase) | PASS |
| TC-1-RECEIPT | Receipt validated from PO-linked picking | PASS |
| TC-3-ACTIVITY | Activity reminder fired on receipt | PASS |
| TC-1-LC-CREATE | Landed cost created on PO receipt | PASS |
| TC-1-LC-VALIDATE | Landed cost validated on PO-linked receipt | PASS |
| TC-2-RECEIPT | Manual non-PO receipt created and validated | PASS |
| TC-2-BLOCK | Gate blocked non-PO landed cost (UserError with PO/receipt message) | PASS |
| TC-4-COST | SoyaBean standard_price ₦848.54 (landed cost absorbed in AVCO valuation) | PASS |
| TC-4-LC-ABSORBED | Cost ₦848.54 > base ₦710/kg → landed cost included in valuation | PASS |

### Key findings

- Gate message confirmed: *"Landed cost blocked: receipt 'CW/IN/XXXXX' was not created from a
  Purchase Order. Only purchase order receipts can receive landed costs."*
- SoyaBean AVCO cost updated from ₦710 → ₦848.54 after TC-1 landed cost absorption
- Activity reminder on PO receipt fires via `stock_landed_cost_po_check` module hook
- Non-PO receipts are correctly blocked at `button_validate()` on the landed cost form

### Outcome

Procurement traceability gate confirmed working end-to-end on live Famoil DB. The
`stock_landed_cost_po_check` module correctly enforces the PO→Receipt→Landed Cost chain.
SoyaBean procurement cost absorption validated (₦848.54/kg AVCO). FAMOIL_ROADMAP.md §7
"procurement traceability validation" objective complete.

---

## Milestone — Batch Yield Log Module (v1.19.0, 2026-12-17)

### Context

Standard Odoo MRP is output-first: you specify how many units to produce and the BOM
back-calculates component consumption. In agro-processing (soybean extraction), the
real-world workflow is input-first: a fixed batch of soybeans enters the press; actual
outputs (crude oil, cake, waste) are only known after the run. Without capturing actual
per-batch data the BOM yield ratio (14%) cannot be validated or improved over time.

DEC-017 addressed this by sequencing: (B) a parallel yield data-capture layer first, then
(C) an input-driven MO entry wizard once ≥20 records have established a yield baseline.

### Work done (WP-MFG-01)

- `custom_addons/famoil_yield_log/` created — 9 files:
  - `__manifest__.py` (depends: mrp, uom; v17.0.1.0.0)
  - `models/famoil_batch_yield.py`
    - `famoil.batch.yield`: header (date, stage, input product/qty, optional MO link,
      state draft/confirmed); confirmed records locked by `write()` override;
      `action_reset_draft()` restricted to `mrp.group_mrp_manager`
    - `famoil.batch.yield.line`: per-output product, actual qty, yield_pct (computed);
      related batch_date/stage/input_qty stored for pivot group-by
  - `views/famoil_batch_yield_views.xml`: form (statusbar, mass-balance alert, inline lines),
    tree, search (stage/state filters, group-by month/stage), pivot on lines
    (batch_date × product × yield_pct/actual_qty), menus under Manufacturing → Reporting → Batch Yield
  - `security/ir.model.access.csv`: MRP User (CRUD + line unlink on draft; header unlink blocked); MRP Manager (full)
  - `data/sequences.xml`: YIELD/YYYY/XXXX
  - `tests/test_famoil_yield_log.py`: 41 unit tests (see below)
- DEC-017 added to DECISION_LOG.md
- WP-MFG-01 + WP-MFG-02 added to FAMOIL_ROADMAP.md §13
- CLAUDE.md: module list updated, active phase updated, addons path corrected (E1 incidental)
- `scripts/backup_famoil.sh`: hardcoded `/Users/mac/` paths replaced with `${HOME}/...` (E1
  incidental — prerequisite for the pre-install backup; declared in DEC-017-V3; sponsor
  acknowledgment pending at merge)
- `backups/BACKUP_MANIFEST.md`: refreshed after pre-install backup run (E1 incidental)
- MODULE_REGISTRY.md: `famoil_yield_log` entry added
- CHANGELOG.md: v1.19.0 entry added

### Test results

**Smoke tests (Odoo shell, Famoil DB):**

| TC | Scenario | Result |
|---|---|---|
| TC-1 | Create 3 separate confirmed batch records on Famoil DB (YIELD/2026/0001 extraction 1000 kg, YIELD/2026/0002 refining 140 kg, YIELD/2026/0003 extraction 500 kg) | PASS |
| TC-2 | Oil yield % computed correctly (138.5/1000 × 100 = 13.85%) | PASS |
| TC-3 | Mass balance warning fires at 103% output; absent at 99.25% | PASS |
| TC-4 | Optional MO link — record saves without MO | PASS |
| TC-5 | Pivot view: programmatic UAT PASS via JSON-RPC (2026-12-18) — window action, view fields, read_group by stage + batch_date all verified on local Famoil DB | PASS |
| TC-6 | Confirmed record — `action_confirm()` sets state=confirmed | PASS |
| TC-7 | Reset to draft — `action_reset_draft()` restores state=draft | PASS |
| TC-extra | Empty-lines confirm attempt → UserError raised correctly | PASS |

**Unit test suite (`tests/test_famoil_yield_log.py` — 41 tests, all PASS):**

| Test | Covers | Result |
|---|---|---|
| `test_yield_pct_computation` | TC-2: oil 13.85%, cake 84.30% | PASS |
| `test_mass_balance_warning_fires_above_102pct` | TC-3 positive | PASS |
| `test_mass_balance_no_warning_within_limit` | TC-3 negative | PASS |
| `test_mo_link_optional_saves_without_mo` | TC-4: saves without MO | PASS |
| `test_confirmed_header_is_readonly` | TC-6: header write() raises UserError | PASS |
| `test_confirmed_line_write_blocked` | TC-6: line write() raises UserError | PASS |
| `test_confirmed_line_create_blocked` | TC-6: line create() on confirmed → UserError | PASS |
| `test_confirmed_line_unlink_blocked` | TC-6: line unlink() on confirmed → UserError | PASS |
| `test_draft_header_is_editable` | TC-7: draft header editable | PASS |
| `test_draft_lines_add_remove` | TC-7: draft lines add/remove | PASS |
| `test_reset_draft_blocked_for_mrp_user` | Access control: non-manager blocked | PASS |
| `test_reset_draft_allowed_for_mrp_manager` | Access control: manager allowed | PASS |
| `test_confirm_empty_lines_raises` | Confirm with no output lines → UserError | PASS |
| `test_mrp_user_cannot_delete_header` | ACL: MRP User unlink header → AccessError (perm_unlink=0) | PASS |
| `test_mrp_user_can_delete_draft_line` | ACL: MRP User unlinks draft line → succeeds (ORM guard handles confirmed) | PASS |
| `test_mrp_user_cannot_delete_confirmed_line` | ACL+ORM: MRP User unlink confirmed line → UserError | PASS |
| `test_confirmed_header_allows_state_to_draft_for_manager` | Manager write({state:draft}) succeeds | PASS |
| `test_mrp_user_cannot_reset_draft_via_orm` | MRP User direct ORM state→draft → UserError | PASS |
| `test_confirmed_header_unlink_blocked` | unlink() on confirmed header → UserError | PASS |
| `test_direct_orm_confirm_without_lines_blocked` | Direct write(state:confirmed) no lines → UserError | PASS |
| `test_direct_orm_confirm_with_lines_succeeds` | Direct write(state:confirmed) with lines → passes | PASS |
| `test_line_reparent_into_confirmed_blocked` | write(yield_id=confirmed target) → UserError | PASS |
| `test_line_reparent_out_of_confirmed_blocked` | write(yield_id away from confirmed) → UserError | PASS |
| `test_create_with_confirmed_state_forced_to_draft` | create() with state=confirmed forced to draft | PASS |
| `test_non_mrp_user_cannot_create_yield_record` | No MRP group → AccessError on create | PASS |
| `test_mrp_user_can_create_batch` | MRP User create → succeeds | PASS |
| `test_tc1_three_lines_confirm_then_locked` | TC-1 e2e: 3 lines → confirm → all locks verified | PASS |
| `test_mrp_user_can_confirm_draft_record` | MRP User can confirm (not manager-only) | PASS |
| `test_mrp_user_can_add_lines_to_draft` | MRP User can create + write lines on draft | PASS |
| `test_mixed_state_write_raises_for_confirmed_records` | write() on confirmed in mixed set → UserError | PASS |

Executed: 2026-12-18 against Famoil DB (89 modules). Result: **41 passed, 0 failed, 0 errors**.
Fixtures use transient SQL defaults (DDL is transactional in PostgreSQL — rolled back with the class) to handle `sale_line_warn` / `purchase_line_warn` NOT NULL columns on `product_template` when the `sale`/`purchase` modules are installed.

**Rule 10 — Live-DB install compliance note:**
- Pre-install backup: famoil_20261217_2005 (19MB) in backups/BACKUP_MANIFEST.md confirmed before install.
- TC-5 UAT executed against localhost:8069 (local dev DB only — read-only RPC calls; no data written).
- Rollback path: Odoo Apps uninstall drops famoil_batch_yield tables. Full restore via scripts/restore_famoil.sh from famoil_20261217_2005. See DEC-017-V6.
- Sponsor to confirm live-DB install approval at PR merge (Rule 10 requirement).

**Fate of live-DB smoke-test batches (YIELD/2026/0001–0003):**
The three batch records created on the Famoil DB during TC-1 smoke testing (2026-12-17) are
retained as real development-history data, not deleted. They do NOT count toward the 20-record
yield baseline required to trigger WP-MFG-02 (DEC-017 revisit condition), as they were entered
with test quantities and are not representative of actual production runs. When WP-MFG-02 is
scoped, these records should be reviewed and either archived or excluded from the yield baseline
calculation. IMPLEMENTATION_HISTORY retains this note to prevent future confusion.

### Key design decisions

- Per-line `yield_pct` on `famoil.batch.yield.line` replaces header-level
  `oil_yield_pct`/`cake_yield_pct`/`waste_pct` from the original spec. Rationale: avoids
  hardcoding product names into the model; works for any stage and any output product.
  FAMOIL_ROADMAP.md WP-MFG-01 architecture note updated. DEC-017 trade-offs updated.
- `write()` override in `famoil.batch.yield` blocks all writes to confirmed records
  except `{'state': 'draft'}` (the reset path). Prevents silent backdating of yield data.
- `action_reset_draft()` guards on `mrp.group_mrp_manager`; non-managers get `UserError`.
- `uom` added to manifest `depends` (required for `uom.uom` field references).

### Outcome

`famoil_yield_log` is installed and operational on the Famoil DB. Each production batch
can now be recorded with actual input and output quantities. After ≥20 confirmed records
are accumulated, yield trends become visible in the pivot analysis, enabling informed BOM
ratio updates. This satisfies the data-foundation pre-condition for WP-MFG-02 (Option C
input-driven MO wizard).

---

## DEC-019 — Docker extra-addons bind mount (2026-12-20)

**Root cause:** The `odoo:17.0` base image declares `VOLUME /mnt/extra-addons`. Docker creates
an anonymous volume for this path at first container run, shadowing any `COPY` to it in derived
images. On container recreation (e.g. `docker compose up -d`) the anonymous volume from the
prior run is reused, so newly added modules (like `famoil_yield_log`) appear in `ir_module_module`
(installed via a `--stop-after-init` run that used the correct path) but their Python classes are
absent at runtime → `KeyError: 'famoil.batch.yield'`.

**Fix:** `docker/docker-compose.yml` — replace the anonymous volume with an explicit bind mount:
```yaml
- ${CUSTOM_ADDONS_DIR:-../custom_addons}:/mnt/extra-addons:ro
```
`CUSTOM_ADDONS_DIR=/opt/famoil/custom_addons` set in Hetzner `.env`. Defaults to
`../custom_addons` (relative to `docker/`) for local dev — no change needed locally.

**Scenario A (happy path):** `CUSTOM_ADDONS_DIR=/opt/famoil/custom_addons` set in host
`.env`, directory populated via rsync → container recreated with bind mount → custom_addons
directory bind-mounted at `/mnt/extra-addons/` → `famoil_yield_log` Python class loads → no `KeyError`.
Verified on Hetzner 2026-12-20 (session): `docker exec docker-odoo-1 ls /mnt/extra-addons/famoil_yield_log/`
returned module files (`__init__.py`, `models`, `views`, etc.); `ir_module_module` state =
`installed`, `latest_version` = `17.0.1.0.0`; `/web/health` = `{"status": "pass"}`;
container status `Up (healthy)`. Browser pivot test: operator to confirm (KNOWN-GAP-005 tracker).

**Scenario B (violation path):** `CUSTOM_ADDONS_DIR` not set and directory `../custom_addons`
is empty or missing → Docker creates or uses an empty directory → Odoo starts with no custom
modules → views and models from prior installs trigger `KeyError` or `NotFound`. Mitigation:
pre-deploy checklist (step 2) requires confirming directory is populated and readable before
any container recreate. Scenario B has NOT been exercised on a drill stack — it is accepted as
a known operational risk (documented in ISSUE-015) with the preflight checklist as the control.

**2026-12-20 Hetzner deploy backup record (Rule 10 — DEVIATION):** The module `-i` install
ran on 2026-12-20. The last backup was `famoil_pre_yield_log_20261218_2147.dump` taken 2026-12-18
(48 hours before install, not within the 6-hour window Rule 10 requires for live DB mutations).
**Rule 10 Deviation recorded:** No fresh backup was taken immediately before the 2026-12-20
`-i famoil_yield_log` command. Post-hoc mitigation: a fresh backup should be taken now. The
2026-12-18 dump is the nearest recovery point. Future deploys must follow the checklist.

**Portability note:** `docker/Dockerfile` COPY of `custom_addons/` to `/mnt/extra-addons/`
remains in the image but is shadowed by the bind mount in compose deployments. The image layer
is harmless but effectively dead weight for compose use. CI `docker-build.yml` does a build-only
dry-run; it does not run the container, so the missing bind source has no impact in CI.

**Rollback procedure:**
1. Take a DB backup first: `docker exec <db-container> pg_dump -U odoo -F c -d Famoil > /data/famoil/backups/pre_rollback_$(date +%Y%m%d_%H%M).dump`
2. Revert the bind-mount line in `docker-compose.yml` to remove it (restoring anonymous volume behaviour).
3. `docker compose -f docker/docker-compose.yml --env-file docker/.env up -d --force-recreate --renew-anon-volumes --no-deps odoo`
4. Note: when the mount spec changes, Docker creates a NEW anonymous volume filled from the
   image's own `/mnt/extra-addons` layer (the Dockerfile COPY). The image contains all modules
   that were in `custom_addons/` at the last `docker compose build`. Modules added via rsync
   after the last build will be absent — recover them with `docker cp` or rebuild the image.

**Pre-deploy checklist for future module additions:**
> See also: `docs/deployment/DOCKER_MIGRATION.md` — "Deploying addon changes" section
> (the DOCKER_MIGRATION runbook is the authoritative copy; this checklist adds detail for context).
1. Take a DB backup before any `-i`/`-u` step (Rule 10):
   ```bash
   docker exec <db-container> pg_dump -U odoo -F c -d Famoil      > /data/famoil/backups/pre_<module>_$(date +%Y%m%d_%H%M).dump
   # Filestore backup (get real volume name from running container):
   VOL=$(docker inspect docker-odoo-1      --format '{{range .Mounts}}{{if eq .Destination "/var/lib/odoo"}}{{.Name}}{{end}}{{end}}')
   TS=$(date +%Y%m%d_%H%M)
   docker run --rm -v "${VOL}:/data" -v /data/famoil/backups:/out alpine      sh -c "tar -czf /out/filestore_${TS}.tar.gz /data &&             tar -tzf /out/filestore_${TS}.tar.gz | grep -q 'filestore/Famoil' && echo filestore_ok"
   ```
   Confirm sponsor approval for the live-DB install step.
2. Confirm the mount source the running container sees (use `docker inspect`, not the shell
   environment, to get the actual value Docker resolved):
   ```bash
   ADDONS=$(docker inspect docker-odoo-1 --format      '{{range .Mounts}}{{if eq .Destination "/mnt/extra-addons"}}{{.Source}}{{end}}{{end}}')
   echo "Mount source: $ADDONS"
   ls "$ADDONS" | wc -l  # must show ≥1 module
   # If container is not running yet, use compose config (run from docker/ folder):
   # cd /opt/famoil/docker
   # docker compose --env-file .env config --format json    #   | python3 -c "import json,sys; c=json.load(sys.stdin);    #     mounts=[v for v in c['services']['odoo']['volumes'] if v.get('target')=='/mnt/extra-addons'];    #     print(mounts[0]['source'] if mounts else 'NOT_FOUND')"
   ```
3. Rsync the module (use literal host path, not variable, to avoid expansion bugs):
   `rsync -az --delete --dry-run <local_module>/ <user>@<host>:/opt/famoil/custom_addons/<module>/`
   Review dry-run output, then remove `--dry-run` to apply.
4. Confirm permissions (dirs need `x`; files need `r`):
   `ssh <user>@<host> chmod -R o+rX /opt/famoil/custom_addons/<module>/`
5a. NEW module (first install):
   `docker compose -f docker-compose.yml --env-file .env run --rm odoo odoo -d Famoil -i <module> --stop-after-init`
5b. UPDATED module (already installed — apply changes):
   `docker compose -f docker-compose.yml --env-file .env run --rm odoo odoo -d Famoil -u <module> --stop-after-init`
6. Restart Odoo (`restart` for a code-only change; `up -d --force-recreate` if compose settings also changed):
   `docker compose -f docker-compose.yml --env-file .env restart odoo`
7. Verify module loads — check directory and DB state:
   `docker exec <odoo-container> ls /mnt/extra-addons/<module>/`
   `docker exec <db-container> psql -U odoo -d Famoil -c "SELECT name, state FROM ir_module_module WHERE name='<module>';"`
   Check Odoo logs for `KeyError` or `ImportError`; resolve before confirming done.
