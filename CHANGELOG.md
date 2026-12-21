# CHANGELOG

## v1.19.2 — 2026-12-21 — Docker extra-addons bind mount (DEC-019)

- **fix(docker):** Replace anonymous `/mnt/extra-addons` volume with parameterised read-only
  bind mount `${CUSTOM_ADDONS_DIR:-../custom_addons}:/mnt/extra-addons:ro` in
  `docker/docker-compose.yml`. Resolves `KeyError: 'famoil.batch.yield'` on Hetzner caused by
  the `odoo:17.0` base-image VOLUME declaration shadowing COPYed addons at runtime (DEC-019).
- `docker/.env.example`: document `CUSTOM_ADDONS_DIR` with Hetzner example value.
- Deployment workflow: set `CUSTOM_ADDONS_DIR` in host `.env`, rsync module to that path →
  `docker compose run --rm odoo odoo -d Famoil -i <module> --stop-after-init` →
  `docker compose restart odoo`. No anonymous volume needed. Portable: local dev uses default.
- Rule 10 Deviation recorded: 2026-12-20 Hetzner module install ran without a fresh backup
  (last backup 2026-12-18); recorded in IMPLEMENTATION_HISTORY.md DEC-019 section.
- KNOWN-GAP-005 opened: browser pivot test on Hetzner (TC-5 UI) — module state=installed,
  `KeyError` resolved; operator confirmation of page load still pending.

## v1.19.1 — 2026-12-18 — TC-5 UAT PASS + pivot correctness + write() edge case (WP-MFG-01)

- **TC-5 PASS (KNOWN-GAP-002 RESOLVED):** Pivot view UAT via JSON-RPC against local Famoil DB —
  window action (view_mode: pivot,tree), pivot fields (batch_date, stage, product_id, yield_pct,
  actual_qty), and read_group by stage + batch_date all verified. Post-merge UI test on
  Hetzner recommended.
- **yield_pct pivot aggregation fixed:** removed `group_operator='avg'`; default `sum` is correct
  for within-batch pivot (sum of per-line fractions = total batch yield %). DEC-017-U1 updated.
- **write() confirm+line-removal edge case fixed:** post-write check catches
  `write({'state':'confirmed','line_ids':[(5,0,0)]})` leaving no lines. Test added.
- CHANGELOG E1 note updated; CLAUDE.md module count corrected (12→13); sponsor acceptance recorded.

## v1.19.0 — 2026-12-18 — Batch Yield Log Module (WP-MFG-01 / DEC-017)

**New custom module: `famoil_yield_log` v17.0.1.0.0 — input-first manufacturing data capture.**

Addresses the structural gap between Odoo's output-first MRP and agro-processing reality where
only inputs are known upfront; actual outputs are weighed after each production run.

- New models: `famoil.batch.yield` (header) + `famoil.batch.yield.line` (per-output lines)
- Computed yield % per output line — quantities converted to input UoM before dividing
  (e.g. 140000g output on 1000kg input → 14%, not 14000000%)
- Mass balance sanity check: warning (not block) when total output > 102% of input;
  all line quantities converted to input UoM before summing
- Confirmed records are server-side read-only (`write()` override); only mrp.group_mrp_manager
  may reset to draft via `action_reset_draft()`
- Views: form with statusbar + mass-balance alert, tree/list, pivot analysis
  (batch_date × product × yield_pct), search with stage/state filters
- Menu: Manufacturing → Reporting → Batch Yield → Batch Yield Log / Yield Analysis
- YIELD/YYYY/XXXX sequence via `ir.sequence`
- ACLs: MRP User (CRUD + line unlink on draft records; header unlink blocked); MRP Manager (full)
- DEC-017 decision log added (Option B now; Option C deferred to WP-MFG-02 after ≥20 records)
- WP-MFG-01 acceptance criteria: TC-1 through TC-7 all PASS. 41 automated unit tests (41 PASS,
  0 FAIL) cover TC-1 through TC-4, TC-6, TC-7. TC-5 (pivot UAT) PASS via programmatic
  JSON-RPC — KNOWN-GAP-002 RESOLVED (see v1.19.1 above)
- Unit tests cover: TC-2 through TC-4, TC-6, TC-7, line immutability (create/write/unlink),
  access control (manager / non-manager), quantity constraints (positive input/output), UoM
  category mismatch rejection, UoM same-category conversion correctness, mixed-UoM header
  totals, mass-balance warning, confirm+line-removal edge case
- Security tightened (round 6): `write()` state→draft path now enforces `mrp.group_mrp_manager`
  at ORM level (closes XMLRPC bypass); `unlink()` on confirmed headers blocked (UserError)
- Fixed `scripts/backup_famoil.sh` hardcoded `/Users/mac/` paths → `${HOME}/...` for
  current machine; `backups/BACKUP_MANIFEST.md` refreshed (2026-12-17 backup run);
  `CLAUDE.md` addons-path corrected (`odoo/addons` was missing)
  _(out-of-spec E1 minor scope — machine migration path fix and environment correction;
  acknowledged in DEC-017-V3; sponsor acceptance recorded in DEC-017, 2026-12-18)_
- Installed on Famoil DB (89 modules, 0 errors)

## v1.18.1 — 2026-11-30 — Procurement Traceability Validation (WP-PM-01)

**End-to-end procurement chain validated on live Famoil DB (10/10 PASS).**

- `stock_landed_cost_po_check` gate confirmed: non-PO receipts correctly blocked from landed cost validation
- SoyaBean AVCO cost validated: ₦848.54/kg (absorbed ₦50,000 transport cost on 1,000 kg receipt)
- Activity reminder on PO receipt confirmed firing
- FAMOIL_ROADMAP.md §7 "procurement traceability validation" objective ticked off
- IMPLEMENTATION_HISTORY.md milestone added

## v1.18.0 — 2026-11-25 — Governance Standards Uplift (WP-GOV-01)

### Added
- **CLAUDE.md §8**: 10 AI-agent operating rules (native-first investigation, OCA-first, no core modification, architectural implications before coding, no ORM bypass without documentation, mandatory automated tests, regression checks, multi-scenario acceptance, maintain governance docs, no live DB changes without approval)
- **`docs/ODOO17_BREAKING_CHANGES.md`** (new): Reference catalogue of 6 known Odoo 16→17 breaking patterns with ERP-AGRO context and open questions OQ-GOV-01/OQ-GOV-02/OQ-GOV-04
- **`scripts/pre_review_check.py`** (new): Static pre-review checker — 6 checks: inline imports, create() decorator, ACL XML ID references, hardcoded database ID constants, Odoo 16→17 version-compat (branch-changed XML scope), hardcoded secrets (excluding odoo/ and venv/)
- **`scripts/tests/test_pre_review_check.py`** (new): 19 unittest cases covering all 6 checks; all pass
- **`docs/famoil_erp_template/FAMOIL_ROADMAP.md`**: §12 Governance Uplift Work Items section
- **`docs/famoil_erp_template/DECISION_LOG.md` DEC-018**: Design decisions for branch-scoped XML check, skip_dirs scope, hardcoded-ID check, 10-rule set, OQ-GOV-01 through OQ-GOV-10
- **`docs/MODULE_REGISTRY.md`**: SCR-001 entry for scripts/pre_review_check.py
- **`docs/architecture/GOVERNANCE_ENGINE.md`**: Pre-Review Enforcement Gate section

---

## v1.17.0 — 2026-11-18 — Docker Containerisation + Governance Onboarding (DEC-014)

**Docker packaging — full portable image ready for migration.**

**Governance:**
- Project onboarded to Software Factory governance pod ERP-AGRO (SPEC-GOV-ENF-001)
- `.governance.json` committed: briefing_docs, code_paths, live_databases, required_doc_updates
- `AGENTS.md` and `.github/workflows/governance.yml` added
- DEC-014 (Docker containerisation spec) added to DECISION_LOG.md
- DEC-015 (`.gitignore` layering guard for `custom_addons/nadf_*`) backfilled to close G3-E1

**Docker image:**
- `docker/Dockerfile` — Odoo 17 base image + custom_addons + OCA web addons baked in
- `docker/docker-compose.yml` — Full stack with PostgreSQL 16, named volumes, healthcheck
- `docker/odoo.conf` — Docker-tuned config (workers=0 default, proxy_mode, security hardening)
- `docker/.env.example` — Environment variable template (credentials never committed)
- `docker/entrypoint-wrapper.sh` — injects `ADMIN_PASSWD` from `.env` into `odoo.conf` at
  container start; strips `\n`/`\r` to prevent config-file injection
- `docker/oca_addons/` — 10 OCA web addons committed for self-contained build context:
  `web_responsive`, `web_environment_ribbon`, `web_notify`, `web_refresher`,
  `web_theme_classic`, `web_dialog_size`, `web_m2x_options`, `web_pivot_computed_measure`,
  `web_search_with_and`, `web_remember_tree_column_width`

**Migration scripts:**
- `scripts/export_for_docker.sh` — exports DB (pg_dump -F c) + filestore.tar.gz + MANIFEST.txt
- `scripts/import_to_docker.sh` — imports DB + filestore into running Docker stack
- `scripts/docker_smoke_test.sh` — acceptance gate: TCP port check + werkzeug log confirmation

**Documentation:**
- `docs/deployment/DOCKER_MIGRATION.md` — end-to-end guide: build, start, export, migrate,
  verify, day-to-day operations, production hardening checklist

**Deployment impact:** FamOil can now be migrated to any Docker-capable host (Linux VPS,
cloud VM, on-premise server) with a single `docker compose up` after importing the data export.

---


## v1.16.0 — 2026-06-04 — Sales Workflow Maturity COMPLETE

**Sales workflow milestone closed. All items validated end-to-end.**

**Customer master data fixed:**
- 30-day credit payment term created (id=14, nb_days=30)
- Frank Oil: Distributor NGN pricelist (id=4) + Immediate Payment (id=1)
- Sahad Oil Traders: Distributor NGN pricelist (id=4) + 30-day credit (id=14)
- Reno Hotel: Default NGN pricelist (id=1) + Immediate Payment (id=1)
- Sahad credit_limit=₦1,500,000; use_partner_credit_limit=True

**Inventory and cost baselines set:**
- FG stock initialised: 20 units RSO 25L + 40 units RSO 5L via inventory adjustment (FG Warehouse)
- Lot LOT-RSO25L-20260601 created and assigned to RSO 25L batch
- RSO 25L standard_price=₦97,692 (reverse 30% markup from ₦127,000 list)
- RSO 5L standard_price=₦25,385 (reverse 30% markup from ₦33,000 list)

**End-to-end SO → 3-step delivery → invoice → payment — VALIDATED:**
- S00038 / Frank Oil Distributor / 5 × RSO 25L @ ₦120,650 (5% dist. discount)
- Subtotal ₦603,250 + VAT 7.5% ₦45,244 = **₦648,494 total**
- PICK CW/PICK/00007 → PACK CW/PACK/00007 → OUT CW/OUT/00008: all done ✓
- Invoice INV/2026/00006 posted; Payment PBNK1/2026/00004 (₦648,494) posted ✓
- FG stock: 20 → 15 units RSO 25L confirmed ✓
- Frank AR outstanding: ₦0 after payment ✓

**Credit limit enforcement — VALIDATED (Sahad, limit ₦1.5M):**
- Test B: 10 units (₦1,296,988 incl. VAT) → **CONFIRMED** ✓
- Test A: 12 units (₦1,556,385 incl. VAT) + ₦1.3M pending = ₦2.85M → **BLOCKED** with full breakdown UserError ✓
- Enforcement via base.automation on SO confirmation — no custom module required

**Leftover test SO cancelled:**
- S00037 (Sahad, 10 units, state=sale, no deliveries validated) → cancelled cleanly

---

## v1.15.0 — 2026-06-02 — Stage-Specific MTO Routes

**Problem:** MTO route (route 1) rule 30 points to generic op type 24. If inventory manager
triggers Replenish on Order / MTO for any FamOil manufacturing product, the wrong op type
fires → BOM lookup fails → MO created without BOM or components (same failure mode as v1.14
incident). Inventory managers can fire MTO independently of scheduler replenishment.

**Solution — 3 stage-specific MTO routes created (make_to_order, propagate_cancel=True):**
- Route 23 "Extraction MTO" → rule 46 → op type 79 (Extraction Manufacturing), BOM 10 ✓
- Route 26 "Refining MTO"   → rule 49 → op type 127 (Refining Manufacturing), BOM 15 ✓
- Route 27 "Packaging MTO"  → rule 50 → op type 128 (Packaging Manufacturing), BOM 208/209/210 ✓

**Product route assignments (final state — both Manufacture + MTO coexist per product):**
- Crude Soya Oil: Extraction Manufacture (stock) + Extraction MTO (order)
- Refined Soya Oil: Refining Manufacture (stock) + Refining MTO (order)
- RSO 25L/5L/1L: Packaging Manufacture (stock) + Packaging MTO (order)

**Validation — BOM match confirmed for all 3 MTO routes:**
- Extraction MTO rule 46 → op type 79 → BOM 10 found ✓
- Refining MTO rule 49 → op type 127 → BOM 15 found ✓
- Packaging MTO rule 50 → op type 128 → BOM 208 found ✓

**Architecture note:** Manufacture routes (make_to_stock) = batch/scheduler replenishment.
MTO routes (make_to_order) = demand-driven MOs linked to specific SO or downstream MO.
Both coexist. Inventory manager can use either path; correct op type guaranteed in both cases.

---

## v1.14.0 — 2026-06-01 — Manufacturing Route Architecture Remediation

**Incident:** CW/MO/00006 (and 00007, 00008) created with no BOM, no components via
Replenish → Manufacturing. Root cause: Manufacture route hardwired to generic op type 24;
all BOMs require stage-specific op types 79/127/128 — lookup failed silently.

**Corrective actions:**
- CW/MO/00006: phantom 230.12 kg Crude Soya Oil removed by inventory adjustment (operator)
- CW/MO/00007, CW/MO/00008: confirmed phantom (no BOM, no components, op type 24), cancelled

**Preventive architecture — 3 stage-specific manufacture routes created:**
- Route 20 "Extraction Manufacture" → rule 43 → op type 79 (Extraction Manufacturing)
- Route 21 "Refining Manufacture"   → rule 44 → op type 127 (Refining Manufacturing)
- Route 22 "Packaging Manufacture"  → rule 45 → op type 128 (Packaging Manufacturing)

**Product route assignments corrected:**
- Crude Soya Oil: Extraction Manufacture only (removed Buy + generic Manufacture)
- Refined Soya Oil: Refining Manufacture only (was Buy only — was never correctly set)
- RSO 25L/5L/1L: Packaging Manufacture only (was Buy only)
- SoyaBean: Buy only (unchanged — correct)
- Soya Cake, SoapStock: Buy only (byproducts — unchanged)

**Replenishment validation (all 3 stages) — PASS:**
- TEST A: Crude Soya Oil replenishment → op type 79, BOM 10, components loaded ✓
- TEST B: Refined Soya Oil replenishment → op type 127, BOM 15, 4 components ✓
- TEST C: RSO 5L replenishment → op type 128, BOM 209, 3 components ✓

**Op type audit and archival:**
- Op type 16 ("Manufacturing"): CHIC1-era orphan — 2 lingering CHIC1 MOs cancelled (CHIC1/MO/00014 confirmed, CHIC1/MO/00016 draft), op type archived
- Op type 24 ("Manufacturing"): warehouse default, referenced by route rules 29/30 — retained, no open MOs

**Active manufacturing op types post-remediation:**
- [24] Manufacturing — warehouse default, route rules 29/30, no open MOs
- [79] Extraction Manufacturing — route rule 43, legitimate open MOs
- [127] Refining Manufacturing — route rule 44, legitimate open MOs
- [128] Packaging Manufacturing — route rule 45, legitimate open MOs

## v1.12.0 — 2026-05-30 — Sales Workflow MVP: Pricing, Customers, Pricelist

- Set product list prices at 30% markup on production cost (chain-computed from BOM):
  - Crude Soya Oil: ₦4,500/kg | Refined Soya Oil bulk: ₦5,200/kg
  - Refined Soya Oil 25L: ₦127,000/unit | Refined Soya Oil 5L: ₦24,000/unit
  - Soya Cake: ₦500/kg | SoapStock: ₦200/kg
- Set invoice_policy = 'delivery' on all FamOil products (invoice on delivered qty, not order qty)
- Disabled sale_ok on 45 demo furniture/office products (no longer pollute sales product dropdown)
- Created pricelist "Distributor NGN (5% Discount)": 5% off all products, NGN, company=FamOil FTZ
- Enabled discount per SO line column (group_discount_per_so_line)
- Created 3 customers:
  - Frank Oil Distributor — Distributor pricelist, Immediate Payment
  - Sahad Oil Traders — Distributor pricelist, 30-day credit
  - Reno Hotel — Default NGN pricelist, Immediate Payment
- Set admin and demo users default company → FamOil FTZ (was My Company SF)
- End-to-end SO → 3-step delivery (Pick/Pack/Ship) → invoice flow validated
- Known gap: 5L/1L Jerrycan and Labels cost = ₦0 (placeholder); RSO 5L/1L prices understated
- Known gap: Sahad credit limit not enforceable natively in Odoo Community

## v1.11.0 — 2026-05-29 — Warehouse Hygiene: Putaway Rule and Demo Warehouse Archival

- Added putaway rule: SoyaBean → `Famoil/Stock/RM Warehouse` (was missing; SoyaBean was landing at `Famoil/Stock` parent)
- All 7 putaway rules now cover full product routing (Crude Soya Oil, Refined Soya Oil, SoapStock, Soya Cake, RSO 5L, RSO 25L, SoyaBean)
- Archived Chicago 1 warehouse (FamOil FTZ company) + 2 associated picking types
- Archived YourCompany warehouse (My Company San Francisco) + 4 associated picking types
- Cancelled 26 open demo/test pickings and 3 demo MOs (furniture — Desk Combination, Table, Table Top) prior to archival
- Moved 1,960 kg SoyaBean from CHIC1/Stock → Famoil/Stock/RM Warehouse (stock correction for test POs that used wrong picking type)
- Zeroed 32 YourCompany demo stock quants (furniture demo data) via inventory adjustment
- Active warehouses now: FamOilWH (FamOil FTZ) and NG Company only
- Removed "Demo warehouses not yet archived" from CLAUDE.md known issues

## v1.10.0 — 2026-05-29 — Procurement Maturity: Landed Costs and Integrity Module

- Installed `stock_landed_costs` (native Odoo, LGPL-3) — 88 modules now loaded
- Created account `570000 — Freight & Haulage Expense` (type=expense, company=FamOil FTZ)
- Created landed cost service products (via UI):
  - `SoyaBean Freight & Haulage` — split method: By Quantity — account 570000
  - `Weighbridge Fee` — split method: Equal — account 570000
- Created custom module `stock_landed_cost_po_check` v17.0.1.0.0:
  - Constraint on `button_validate`: blocks landed costs on non-PO receipts and
    outgoing/internal transfers — prevents wrong-receipt assignment
  - Automated activity on receipt validation: schedules "todo" task reminding
    operator to enter landed costs for every validated SoyaBean PO receipt
  - Depends: stock_landed_costs, purchase_stock, base_automation, mail
  - 3-test suite: all pass (valid PO allowed, non-PO blocked, outgoing blocked)
- Workflow: haulage vendor bill (separate from goods vendor) → Create Landed Costs
  → link receipt → validate → SoyaBean unit cost absorbs freight automatically
- CLAUDE.md: procurement checklist and backup status updated

## v1.9.0 — 2026-05-29 — Procurement Maturity: RFQ Workflow and Vendor Pricelists

- Configured vendor pricelists (product.supplierinfo) for SoyaBean on 3 vendors:
  - Kaduna Soybean Traders Ltd: ₦710/kg, min 500 kg, 3-day lead
  - Niger State Farmers Cooperative: ₦705/kg, min 1,000 kg, 5-day lead
  - Benue Agro Aggregators Ltd: ₦718/kg, min 500 kg, 7-day lead
- Removed stale demo supplierinfo entry (Industrial Consumables Ltd at ₦660/kg)
- RFQ workflow validated end-to-end via Odoo Python shell (6 tests):
  - Vendor price auto-fills on RFQ creation from pricelist ✓
  - RFQ draft → sent (email dispatch) → to approve → purchase ✓
  - Niger State min_qty=1,000 enforced (no seller below threshold) ✓
  - Full approval gate integration confirmed ✓
- CLAUDE.md: backup status and procurement checklist updated

## v1.8.0 — 2026-05-29 — Procurement Maturity: PO Approval Workflow

- Configured PO approval workflow (two-step validation) on FamOil FTZ company:
  - `po_double_validation = 'two_step'` (was already set; confirmed active)
  - `po_double_validation_amount` updated from ₦500,000 → ₦200,000
  - Threshold rationale: captures all SoyaBean batch purchases (₦710k/batch) and
    most raw material orders for anti-fraud control
- Workflow validated end-to-end via Odoo Python shell:
  - PO above threshold (demo user) → state = `to approve` ✓
  - Admin approves → state = `purchase` ✓
  - PO below threshold (demo user) → state = `purchase` directly ✓
- User role assignments confirmed: admin = Purchase Administrator (approver),
  demo = Purchase User (requester)
- CLAUDE.md: backup status updated; procurement progress checklist added
- Backup: `famoil_20260529_0726` (post-configuration, custom format)

## v1.7.0 — 2026-05-28 — Post-Restore Governance Synchronization

- CLAUDE.md v1.2.0: updated active phase to "Procurement Maturity & Operational Workflow
  Expansion"; added RESTORE VALIDATION STATUS section; updated backup status (latest:
  famoil_20260528_1814, custom format); resolved stale known issue (restore drill removed);
  updated scripts count (4→5); fixed stale workflow status ("pending remote" → "active")
- PLATFORM_ROADMAP.md v1.2: marked RESTORE DRILL as COMPLETE with Drill 2 results;
  added milestones v1.4.0-roadmap-institutionalization and v1.5.0-restore-validated to
  Phase 4; renumbered priorities (Procurement is now Priority 1); updated risks (removed
  "restore drill not yet validated", added off-machine sync and operator-driven risks);
  updated Section 11 current focus (removed "restore validation")
- FAMOIL_ROADMAP.md v1.1: updated current strategic priority; updated Phase 4 with
  restore drill outcome and milestone; updated Section 6 priority order (Procurement #1);
  updated Section 7 next phase (Procurement Maturity replaces Restore Drill); updated
  risks; removed stale "restore governance matures" condition
- AI_ONBOARDING_V2.txt v2.1: Rule 10 updated with current active phase and restore
  validation status
- DECISION_LOG.md: added DEC-011 — backup format architectural decision (pg_dump -F c,
  rationale, validation, alternatives, trade-offs, revisit conditions)
- Git tag v1.5.0-restore-validated created at f083a9a

## v1.6.0 — 2026-05-28 — Backup Architecture Upgrade and Restore Validation

- Upgraded backup format from `pg_dump -F p` (plain text) to `pg_dump -F c` (custom):
  - Resolves `ir_attachment` restore failure (875/875 attachments now restored)
  - Dump file: `Famoil.dump` (6MB, self-compressed) replaces `Famoil.sql` (17MB)
  - Restore: `pg_restore --disable-triggers -j 4` — requires `odoo` superuser role (confirmed)
- Created `scripts/restore_famoil.sh`:
  - Full restore procedure in one script (DB drop/create, pg_restore, filestore, validation)
  - Built-in validation: ir_attachment count, PDF count, image count, filestore integrity
  - `--production` flag with `CONFIRM` prompt for production restores
  - Backward-compatible: auto-detects `.dump` vs `.sql` and warns on legacy format
- Restore Drill 1 (plain format): PARTIAL PASS — ir_attachment 0/875, all else 100%
- Restore Drill 2 (custom format): FULL PASS — ir_attachment 875/875, PDF served HTTP 200
- Updated `docs/BACKUP_AND_RECOVERY.md` v2.0: new format docs, recovery procedure, drill log
- Updated `docs/operations/RESTORE_DRILL.md`: Drill 2 full report and summary table
- Updated `docs/famoil_erp_template/IMPLEMENTATION_HISTORY.md`: milestone recorded

## v1.5.0 — 2026-05-28 — Two-Level Roadmap Architecture Institutionalized

- Integrated `docs/famoil_erp_template/FAMOIL_ROADMAP.md` (FamOil operational execution roadmap)
  into full governance architecture alongside `docs/roadmap/PLATFORM_ROADMAP.md`
- Fixed `FAMOIL_ROADMAP.md`: removed duplicate plain-text header; replaced U+2028 LINE SEPARATOR
  characters with proper pipe delimiters throughout
- Updated `docs/roadmap/PLATFORM_ROADMAP.md` § 10: removed stale Risk 3
  ("roadmap intelligence partially centralized") — now resolved by two-level roadmap architecture
- Updated `CLAUDE.md`: ACTIVE PHASE section now references both PLATFORM_ROADMAP.md and
  FAMOIL_ROADMAP.md, with distinct roles documented
- Updated `PROJECT_FACTORY_MANUAL.md` v1.3: § 3 document map adds FAMOIL_ROADMAP.md;
  § 4 Roadmap Authority distinguishes platform-level vs template-level authority;
  § 7 onboarding sequence adds FAMOIL_ROADMAP.md at step 5
- Updated `docs/ONBOARDING_GUIDE.md` v1.2: developer checklist, Claude session checklist,
  and key documents table all include FAMOIL_ROADMAP.md with correct read-order position
- Updated `docs/INDUSTRY_TEMPLATE_GUIDE.md` v1.1: added roadmap reference block pointing
  to PLATFORM_ROADMAP.md § 7 (multi-industry expansion strategy) with expansion guard
- Updated `docs/famoil_erp_template/IMPLEMENTATION_HISTORY.md`: recorded two-level roadmap
  architecture milestone
- Duplication resolved: PLATFORM_ROADMAP.md is platform authority; FAMOIL_ROADMAP.md is
  template execution authority; CLAUDE.md is operational cockpit — roles are now distinct,
  documented, and cross-referenced consistently across all governance documents

## v1.4.0 — 2026-05-28 — Roadmap Institutionalization and Governance Maturity

- Created `docs/roadmap/PLATFORM_ROADMAP.md` — authoritative platform roadmap converted
  from `.docx` to governed markdown; establishes vision, sequencing, MVP definition,
  current priorities, and future repository evolution
- Clarified governance document architecture:
  `PLATFORM_ROADMAP.md` (roadmap authority) vs `CLAUDE.md` (operational cockpit) vs
  `IMPLEMENTATION_HISTORY.md` (historical timeline) vs `DECISION_LOG.md` (reasoning record)
- Updated `CLAUDE.md` v1.1.0: stripped roadmap data, added roadmap pointer, fixed stale
  backup status, resolved stale KNOWN ISSUE "no remote connected", updated repo structure
- Updated `PROJECT_FACTORY_MANUAL.md` v1.2.0: added Roadmap and Sequencing Authority section
  (§ 4), updated document relationship map, updated phase table to reflect all phases
  complete, renumbered sections, added PLATFORM_ROADMAP.md to onboarding sequence
- Updated `docs/ONBOARDING_GUIDE.md` v1.1: added PLATFORM_ROADMAP.md to developer and
  AI session reading lists, added to key documents table, updated stale "no remote" rule,
  updated repo structure diagram
- Updated `docs/IMPLEMENTATION_STANDARDS.md` v1.2: added PLATFORM_ROADMAP.md as
  implementation sequencing authority reference in preamble
- Created `docs/famoil_erp_template/IMPLEMENTATION_HISTORY.md`: historical implementation
  timeline covering Phases 1–4 and post-Phase 4 governance maturity
- Duplication removed: roadmap phase tables no longer stored in CLAUDE.md; priority list
  no longer scattered across multiple documents; single authoritative source established

## v1.3.0 — 2026-05-27 — Phase 3 Backup Automation

- Created `scripts/sync_backup_to_gdrive.sh`: rclone-based Google Drive sync;
  uploads famoil_*.tar.gz to gdrive:FamOil_Backups/ERP/; dry-run flag;
  preflight checks for rclone and gdrive remote; logs to gdrive_sync.log
- Created `scripts/com.famoil.backup.daily.plist`: launchd agent running
  backup_famoil.sh daily at 02:00 AM
- Created `scripts/com.famoil.gdrive.sync.plist`: launchd agent running
  sync_backup_to_gdrive.sh daily at 03:00 AM
- Created `docs/deployment/MACOS_BACKUP_AUTOMATION.md`: full launchd setup,
  rclone installation and configuration, log reference, troubleshooting guide
- rclone not yet installed locally — setup required (see MACOS_BACKUP_AUTOMATION.md)

## v1.2.0 — 2026-05-27 — Phase 2 Backup Governance

- Extended `scripts/backup_famoil.sh`: added docs/scripts population, tar.gz
  compression (COMPRESS flag), governance bridge manifest update, retention
  dry-run reporter (no deletions)
- Fixed R-01 (critical gap): created `backups/BACKUP_MANIFEST.md` as governance
  bridge so `backup_check.yml` workflow can validate backup currency
- Fixed `.gitignore`: changed `backups/` → `backups/*` + `!backups/BACKUP_MANIFEST.md`
  so only the manifest (metadata, no sensitive data) is tracked
- Committed pending governance docs: `docs/architecture/ARCHITECTURAL_PRINCIPLES.md`
  (12-principle factory doctrine), Rule 12 in IMPLEMENTATION_STANDARDS.md,
  Architectural Governance section in PROJECT_FACTORY_MANUAL.md
- Updated `docs/BACKUP_AND_RECOVERY.md` v1.1: governance bridge, compression,
  retention report documentation, fresh backup warning
- Remaining risks: no automated scheduling (launchd), no cloud offsite (rclone),
  retention deletion not yet enabled, fresh backup still required

## v1.1.0 — 2026-05-27 — Phase 4 CI/CD Governance Complete

- GitHub remote connected: https://github.com/aliyuumaru-beep/famoil-erp
- All 4 GitHub Actions workflows active (ci_review, doc_lint, backup_check, security_scan)
- Branch protection rules applied on main by operator
- CLAUDE.md updated: all phases COMPLETE, governance engine FULLY ACTIVE
- GOVERNANCE_ENGINE.md updated: Layer 2 status ACTIVE

## v1.0.0 — 2026-05-24

### Phase 2: Configuration Validation
- Removed SoapStock from BOM 10 (crude oil extraction); reassigned 5% cost share to Soya Cake (now 40%)
- Updated COSTING_VALIDATION.md: Soya Cake unit cost ₦335 → ₦383/kg; batch gross loss recalculated
- Fixed operation name typo "Clearning" → "Cleaning" (BOM 10, operation id=6)
- Upgraded `stock_crude_oil_tank_restriction` to v17.0.1.1.0 — replaced hardcoded IDs with runtime name lookups
- Resolved negative quant (-81 kg) in Crude Oil Tank 1 via `_update_available_quantity`
- Corrected misplaced stock: Crude Soya Oil (20 kg parent + 179 kg FG Warehouse → Crude Oil Tank 1), Refined Soya Oil (135 kg parent → Refined Oil Tank 1), SoapStock (5 kg Refined Tank 1 → Soapstock Tank)
- Configured 3-stage manufacturing pipeline operation types (Extraction, Refining, Packaging) with correct source/destination locations
- Added 6 putaway rules routing all manufacturing outputs to correct child locations
- Created and validated full Refined Soya Oil MO (135 kg, BOM 15) via shell script
- Documented native Odoo 17 limitation: no per-BOM-line source location; adopted Rank 1 (parent + child_of) approach
- Added custom module `mrp_component_availability_check`
- Added decisions DEC-008, DEC-009, DEC-010 to DECISION_LOG.md
- Added ISSUE-009 through ISSUE-013 to KNOWN_ISSUES.md (all resolved)
- Backup: `/Users/mac/odoo_backups/famoil_20260522_1133/`

### Phase 3: Commercialisation Framework
- Created INDUSTRY_VARIATION_MATRIX.md — 7 industries scored LOW/MEDIUM/HIGH vs FamOil template
- Created CLIENT_DISCOVERY_TEMPLATE.md — 8-section discovery questionnaire
- Created COMMERCIAL_GUIDE.md (CONFIDENTIAL) — 3-tier pricing (Starter ~13d, Standard ~31d, Enterprise 60-120d)
- Created TEMPLATE_VERSIONING.md — naming convention, fork strategy, upgrade path
- Created DATA_MIGRATION_SCAFFOLD.md — 14-step sequence, CSV templates, SQL validation queries
- Created NIGERIA_COMPLIANCE.md — VAT 7.5%, WHT, PENCOM 18%, ITF 1%, NSITF 1%, NAFDAC, SON, CoA skeleton
- Framework commercialisation readiness: 8.5/10
- Next deployment target: Groundnut oil mill

### Scripts
- `scripts/backup_famoil.sh`
- `scripts/inspect_famoil_config.sh`
- `scripts/process_refined_oil_mo.py` — creates and completes Refined Soya Oil MO (135 kg) via shell
- `scripts/fix_locations_and_routing.py` — stock corrections + putaway rule creation

---

## v0.1-alpha — 2026-05-22

### Phase 1: Inspection & Backup
- Initial agro-processing ERP framework extraction
- Warehouse hierarchy stabilised
- Manufacturing costing validated
- Byproduct architecture documented
- Backup/documentation framework created
- Initial reusable CSV templates created
