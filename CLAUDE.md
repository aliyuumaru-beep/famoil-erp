# CLAUDE.md — Software Factory Session Anchor
# FamOil Industrial ERP Framework
# Version: 1.10.0 | Last updated: 2026-12-21

> This file is read automatically by Claude Code at the start of every session.
> It is the single source of truth for project state. Keep it current.
> Update this file at the end of every phase before stopping.

---

## PROJECT IDENTITY

| Field                | Value                                      |
|---------------------|--------------------------------------------|
| Project Name        | FamOil                                     |
| Industry / Sector   | Soybean Oil Processing (Agro-processing)   |
| Application         | Odoo 17.0.1.3 Community Edition            |
| Database Name       | Famoil (PostgreSQL 16.11)                  |
| Country             | Nigeria                                    |
| Currency            | NGN (Nigerian Naira, ₦)                    |
| Deployment          | Local — macOS (MacBook Air)                |
| Project Directory   | /Users/aliyuumaru/OdooFolder/odoo17        |
| Company (active)    | FamOil FTZ (id=2)                          |
| Server              | localhost:8069                             |

**Start command** (run from /Users/aliyuumaru/OdooFolder/odoo17):
```bash
source odoo/venv/bin/activate
python odoo/odoo-bin -d Famoil -r odoo \
  --addons-path=odoo/odoo/addons,odoo/addons,custom_addons,docker/oca_addons
```

---

## ACTIVE PHASE

**Current phase:** Phase 4 — COMPLETE. All phases 1–4 operational. Restore validation COMPLETE.

**Current active phase:** Dispatch & Logistics Maturity. WP-MFG-01 (Batch Yield Log) MERGED (PR #23, 2026-12-18); deployed to Hetzner 2026-12-20 (v1.19.1). Docker bind-mount fix applied (DEC-019, v1.19.2, 2026-12-21) — `CUSTOM_ADDONS_DIR` required in production `.env` (defaults to `../custom_addons` for local dev); KNOWN-GAP-002 RESOLVED; ISSUE-015 OPEN (host file permissions).

**Sales workflow progress — COMPLETE (v1.16.0):**
- [x] Product list prices — RSO 25L ₦127k, RSO 5L ₦33k, Soya Cake ₦500/kg, Crude Soya Oil ₦4,500/kg
- [x] Invoice policy — delivery (invoice only on confirmed delivery, not on SO)
- [x] Demo products cleaned — 45 demo furniture products disabled from sales
- [x] Distributor pricelist — "Distributor NGN (5% Discount)" id=4 (bakes 5% into price_unit)
- [x] Customers — Frank Oil Distributor (id=138), Sahad Oil Traders (id=139), Reno Hotel (id=140)
- [x] Customer terms — Sahad: 30-day credit (id=14); Frank Oil + Reno: Immediate Payment (id=1)
- [x] Discount column — enabled on SO lines (group_discount_per_so_line)
- [x] RSO standard costs — RSO 25L ₦97,692/unit; RSO 5L ₦25,385/unit
- [x] Credit limit — Sahad ₦1,500,000 enforced via base.automation; use_partner_credit_limit=True
- [x] End-to-end SO → 3-step delivery (pick/pack/ship) → invoice → payment: VALIDATED
  - S00038 / Frank Oil / 5 × RSO 25L / INV/2026/00006 / PBNK1/2026/00004 / ₦648,494
- [x] Credit limit enforcement validated:
  - Test B (10 units, ₦1,296,988): CONFIRMED ✓
  - Test A (12 units, ₦1,556,385): BLOCKED — correct UserError with full breakdown ✓

**Procurement maturity progress:**
- [x] PO approval workflow — CONFIGURED & VALIDATED (two-step, ₦200,000 threshold)
- [x] RFQ workflow — CONFIGURED & VALIDATED (draft→sent→to approve→purchase)
- [x] Vendor pricelists — 3 SoyaBean vendors configured (Kaduna ₦710, Niger ₦705, Benue ₦718)
- [x] Landed costs — CONFIGURED: stock_landed_costs installed; account 570000 created; 2 service products; stock_landed_cost_po_check module active
- [ ] Procurement traceability validation

**Known pricing gaps (non-blocking):**
- RSO 5L price ₦33k reflects updated cost; 1L Jerrycan + Labels still ₦0 placeholder
- RSO standard costs are reverse-markup estimates — will be overwritten by first real MO valuation

**Priority order:**
1. Dispatch & logistics maturity (current)
2. Maintenance maturity
3. Procurement traceability validation
4. Barcode & warehouse operations
5. Off-machine survivability activation [PARTIAL — Docker packaging ✅ v1.17.0; rclone offsite sync pending]
6. Credit limit workflow maturity (DEC-013 ✅ — hard block; manager-override workflow pending)
7. Quarterly restore governance
8. Multi-template expansion

> Full platform roadmap, phase history, MVP definition, and implementation sequencing:
> **`docs/roadmap/PLATFORM_ROADMAP.md`** — authoritative platform source.
>
> FamOil-specific operational roadmap, ERP module status, and phase-level priorities:
> **`docs/famoil_erp_template/FAMOIL_ROADMAP.md`** — FamOil template execution source.

**Governance engine:** Active. See GOVERNANCE ENGINE STATUS below.

**WP-GOV-01 (v1.18.0 — 2026-11-25) COMPLETE:** Governance Standards Uplift delivered — CLAUDE.md §8 (10 AI-agent operating rules), ODOO17_BREAKING_CHANGES.md reference catalogue, scripts/pre_review_check.py static checker (6 checks), 21-test suite, DEC-018, SCR-001, GOVERNANCE_ENGINE.md pre-review gate section. 21/21 tests pass; `gov review` rounds complete (G1/G2/G3 APPROVED_WITH_CONDITIONS — all conditions addressed or carry-forward); `gov verify` → READY (2026-11-30); PR pending sponsor merge.

---

## RESTORE VALIDATION STATUS

| Item | Status |
|------|--------|
| Restore Drill 1 (2026-05-28) | PARTIAL PASS — ir_attachment 0/875 (plain format FK failure) |
| Backup format upgrade (R-01) | COMPLETE — `pg_dump -F c`, `pg_restore --disable-triggers` |
| Restore Drill 2 (2026-05-28) | **FULL PASS** — ir_attachment 875/875, PDFs 16/16, images 844/844 |
| PDF access via Odoo UI | VALIDATED — HTTP 200, 47,172 bytes served |
| Odoo module load on restore | VALIDATED — 83 modules, 0 errors |
| Measured RTO | ≈ 43 seconds |
| Survivability assessment | **Production-grade recoverability validated** |
| Restore script | `scripts/restore_famoil.sh` (full procedure + validation) |

See: `docs/operations/RESTORE_DRILL.md` for full drill reports.

---

## INSTALLED MODULES

**Core ERP (Odoo native):**
`stock`, `stock_account`, `mrp`, `mrp_account`, `account`, `account_payment`,
`account_check_printing`, `sale`, `sale_management`, `sale_stock`, `sale_mrp`,
`purchase`, `purchase_stock`, `purchase_mrp`

**Custom / Third-party addons (in custom_addons/):**

| Module                            | Purpose                                        | Version      |
|----------------------------------|------------------------------------------------|--------------|
| `famoil_yield_log`               | Batch yield log — input/output per batch       | 17.0.1.0.0   |
| `stock_crude_oil_tank_restriction`| Blocks non-Crude-Oil into Crude Oil Tanks      | 17.0.1.1.0   |
| `mrp_component_availability_check`| Blocks MO completion if components short      | current      |
| `accounting_pdf_reports`          | PDF accounting reports                        | third-party  |
| `maintenance_spareparts_v6`       | Spare parts tracking                          | third-party  |
| `om_account_accountant`           | Extended accounting                           | third-party  |
| `om_account_asset`                | Asset management                              | third-party  |
| `om_account_budget`               | Budget management                             | third-party  |
| `om_account_daily_reports`        | Daily accounting reports                      | third-party  |
| `om_account_followup`             | Customer follow-up                            | third-party  |
| `om_fiscal_year`                  | Fiscal year management                        | third-party  |
| `om_recurring_payments`           | Recurring payment automation                  | third-party  |
| `stock_landed_cost_po_check`      | Landed costs gating on PO                    | third-party  |

**OCA Web addons (in `docker/oca_addons/` — DEC-014 / v1.17.0):**
`web_responsive`, `web_environment_ribbon`, `web_notify`, `web_refresher`,
`web_theme_classic`, `web_dialog_size`, `web_m2x_options`,
`web_pivot_computed_measure`, `web_search_with_and`,
`web_remember_tree_column_width`

---

## MANUFACTURING ROUTE ARCHITECTURE

**Stage-specific manufacture routes (as of v1.14.0):**

| Route | ID | Rule | Op Type | Op Type ID | Product | procure_method |
|-------|----|------|---------|------------|---------|----------------|
| Extraction Manufacture | 20 | 43 | Extraction Manufacturing | 79 | Crude Soya Oil | make_to_stock |
| Refining Manufacture | 21 | 44 | Refining Manufacturing | 127 | Refined Soya Oil | make_to_stock |
| Packaging Manufacture | 22 | 45 | Packaging Manufacturing | 128 | RSO 25L/5L/1L | make_to_stock |

**Stage-specific MTO routes (as of v1.15.0) — demand-driven, propagate_cancel=True:**

| Route | ID | Rule | Op Type | Op Type ID | Product | procure_method |
|-------|----|------|---------|------------|---------|----------------|
| Extraction MTO | 23 | 46 | Extraction Manufacturing | 79 | Crude Soya Oil | make_to_order |
| Refining MTO | 26 | 49 | Refining Manufacturing | 127 | Refined Soya Oil | make_to_order |
| Packaging MTO | 27 | 50 | Packaging Manufacturing | 128 | RSO 25L/5L/1L | make_to_order |

**Both route types coexist per product:**
- Manufacture routes (make_to_stock): batch production runs / scheduler replenishment
- MTO routes (make_to_order): demand-driven MOs linked to specific SO/downstream MO; usable by inventory manager via Replenish on Order

**Generic Manufacture route (id=9):** retained for system use but removed from all FamOil products.
**Op type 16 ("Manufacturing"):** CHIC1-era orphan — archived.

---

## MANUFACTURING CONTEXT

**3-Stage Production Pipeline:**

```
1,000 kg SoyaBean (RM Warehouse)
        │
        ▼  STAGE 1 — EXTRACTION (BOM 10, Op Type id=79)
        │  Cleaning → Extrusion → Pressing → Filtration → Bottling
        ├──► 140 kg Crude Soya Oil → Crude Oil Tank 1 (putaway)
        └──► 840 kg Soya Cake → FG Warehouse (putaway)

140 kg Crude Soya Oil (Crude Oil Tank 1)
        │
        ▼  STAGE 2 — REFINING (BOM 15, Op Type id=127)
        │  Neutralization → Bleaching → Deodorization → Final Filtration
        ├──► 135 kg Refined Soya Oil → Refined Oil Tank 1 (putaway)
        └──► 5 kg SoapStock → Soapstock Tank (putaway)

Refined Soya Oil
        │
        ▼  STAGE 3 — PACKAGING (BOMs 208/209, Op Type id=128)
        └──► Refined Soya Oil 25L / 5L → FG Warehouse
```

**Work Centers (Extraction):** Cleaning (₦15k/hr), Extrusion (₦45k/hr),
Pressing (₦75k/hr), Filtration (₦20k/hr), Packaging (₦12k/hr)

**Work Centers (Refining):** Neutralization (id=20), Bleaching (id=21),
Deodorization (id=23)

**Key BOM costing (BOM 10, per batch):**
- Raw material: ₦710,000 (1,000 kg × ₦710/kg SoyaBean)
- Overhead: ₦95,167
- Total: ₦805,167
- Crude Soya Oil unit cost: ₦3,451/kg (60% share)
- Soya Cake unit cost: ₦383/kg (40% share)

---

## CRITICAL RULES FOR THIS SESSION

> Full rules: see docs/IMPLEMENTATION_STANDARDS.md
> Architectural doctrine: see docs/architecture/ARCHITECTURAL_PRINCIPLES.md

**ACTIVE DO NOT rules:**
- DO NOT run git push without explicit operator instruction
- DO NOT modify core Odoo application files in odoo/
- DO NOT delete any existing committed file without operator approval
- DO NOT expose passwords, API keys, or database credentials in any output
- DO NOT make architectural decisions that conflict with docs/architecture/ARCHITECTURAL_PRINCIPLES.md unless the exception is approved and recorded in the Decision Log
- DO NOT commit ERP backup archives (SQL, filestore, tar.gz) to the repository — only `backups/BACKUP_MANIFEST.md` metadata is tracked

**Backup status:**
- Last backup: 2026-05-29 07:53 — `~/OdooFolder/odoo_backups/famoil_20260529_0753/`
- Backup format: `pg_dump -F c` (custom format — `Famoil.dump`, 6MB) — resolves ir_attachment FK issue
- Restore script: `scripts/restore_famoil.sh` — full restore + validation in one script
- Governance bridge: `backups/BACKUP_MANIFEST.md` (must be committed after each run)
- Automated scheduling: launchd plists created — install per `docs/deployment/MACOS_BACKUP_AUTOMATION.md`
- Cloud offsite sync: sync script ready — requires `brew install rclone` + `rclone config gdrive`

---

## GOVERNANCE ENGINE STATUS

| Component                        | Status                  | Notes                              |
|---------------------------------|-------------------------|------------------------------------|
| Hook system (.claude/settings.json) | ACTIVE              | Created 2026-05-27                 |
| PreToolUse — pre_tool_guard.sh  | ACTIVE (BLOCK exit 2)   | Blocks dangerous bash commands     |
| PreToolUse — file_protection_guard.sh | ACTIVE (BLOCK exit 2) | Blocks writes outside repo       |
| PostToolUse — post_tool_validator.sh | ACTIVE (WARN exit 0) | Validates written files           |
| PostToolUse — audit_logger.sh   | ACTIVE (LOG exit 0)     | Logs all bash commands             |
| SessionStart — session_start_loader.sh | ACTIVE (WARN exit 0) | Loads context at session start  |
| Stop — session_end_reporter.sh  | ACTIVE (LOG exit 0)     | Reports session summary            |
| GitHub Actions — ci_review.yml  | ACTIVE                  | Fires on every PR                  |
| GitHub Actions — doc_lint.yml   | ACTIVE                  | Fires on push + PR to main         |
| GitHub Actions — backup_check.yml | ACTIVE               | Fires every Monday 06:00 UTC       |
| GitHub Actions — security_scan.yml | ACTIVE              | Fires on push + PR to main         |
| GitHub Actions — governance.yml | ACTIVE                  | Required gate: fires on every PR; calls governance-gate.yml reusable workflow (G1–G3) |
| GitHub Actions — docker-build.yml | ACTIVE              | Build-only dry-run: fires on PRs + pushes to main that touch docker/** or custom_addons/** |
| Branch protection (main)        | ENABLED                 | Applied by operator 2026-05-27     |
| Last audit log entry            | 2026-05-28              |                                    |
| Last backup verification        | 2026-05-28 (Drill 2 — FULL PASS) |                             |

---

## KNOWN ISSUES

> Full log: see docs/famoil_erp_template/KNOWN_ISSUES.md (22 issues documented — latest: KNOWN-GAP-007)

**Active open issues:**
- Demo company "My Company (San Francisco)" not archived (warehouse archived; company still active)
- Cost method not set on Raw Materials category
- Consumables (Hexane, Lubricant Oil) missing from BOM 10
- Spare parts/consumables list_price = ₦1 (placeholder)
- Off-machine survivability: Docker packaging ✅ v1.17.0 (DEC-014); rclone offsite sync still pending (rclone not installed)
- 5L Jerrycan, 1L Jerrycan, and Labels have ₦0 cost — RSO 5L/1L prices understated
- Sahad Oil Traders credit limit — enforced via base.automation (DEC-013 / v1.16.0); hard block only, no manager-override workflow yet
- GitHub ruleset gaps: 0 required reviewers, all merge methods, claude-review not required (G-5/G-6)
- **KNOWN-GAP-002**: `famoil_yield_log` pivot view (TC-5) — programmatic UAT PASS 2026-12-18 on local DB; deployed Hetzner 2026-12-20; browser confirmation pending (see KNOWN-GAP-005)
- **KNOWN-GAP-005**: Hetzner TC-5 browser pivot test — operator confirmation pending (OPEN; low severity)
- **KNOWN-GAP-006**: Post-deploy backup not taken after 2026-12-20 Hetzner install — Rule 10 deviation; operator action required (OPEN; medium)
- **KNOWN-GAP-007**: Hetzner plain-HTTP (no TLS) — DNS+SSL pending; E3 security risk (OPEN; medium)
- **KNOWN-GAP-003**: `famoil_yield_log` reset-to-draft has no audit trail — accepted for v1; resolve in WP-MFG-02
- **KNOWN-GAP-004**: `famoil_yield_log` no company_id/ir.rule — single-company only; multi-company migration needed for template reuse
- **ISSUE-015**: Docker bind-mount host file permissions — rsynced files need `chmod -R o+rX`; not enforced by scripts (DEC-019 / v1.19.2)

---

## REPOSITORY STRUCTURE

```
/Users/aliyuumaru/OdooFolder/odoo17/
├── CLAUDE.md                        ← this file
├── CHANGELOG.md                     ← version history
├── VERSION                          ← FamOil-Template-v1.0.0
├── PROJECT_FACTORY_MANUAL.md        ← software factory overview
├── .claude/
│   ├── settings.json                ← hook engine config
│   └── hooks/                       ← 6 enforcement scripts
├── .github/
│   └── workflows/                   ← CI/CD workflows (active)
├── docs/
│   ├── IMPLEMENTATION_STANDARDS.md  ← 12 core engineering rules
│   ├── DEPLOYMENT_GUIDE.md
│   ├── TESTING_GUIDE.md
│   ├── CSV_STANDARDS.md
│   ├── MODULE_REGISTRY.md
│   ├── INDUSTRY_TEMPLATE_GUIDE.md
│   ├── BACKUP_AND_RECOVERY.md
│   ├── SECURITY_GUIDELINES.md
│   ├── ONBOARDING_GUIDE.md
│   ├── CHANGELOG.md
│   ├── architecture/
│   │   ├── ARCHITECTURAL_PRINCIPLES.md
│   │   └── GOVERNANCE_ENGINE.md
│   ├── roadmap/
│   │   └── PLATFORM_ROADMAP.md      ← authoritative roadmap and sequencing
│   ├── sops/
│   │   └── CI_CD_RUNBOOK.md
│   └── famoil_erp_template/         ← FamOil-specific docs
├── csv_templates/                   ← 9 reusable import templates
├── custom_addons/                   ← 13 installed modules
├── docker/                          ← Docker packaging (DEC-014 / SPEC-DOCKER-01)
│   ├── Dockerfile                   ← Odoo 17 + custom_addons + OCA addons
│   ├── docker-compose.yml           ← Odoo + PostgreSQL 16 stack
│   ├── odoo.conf                    ← Docker-tuned Odoo config
│   ├── .env.example                 ← credential template (never commit .env)
│   └── oca_addons/                  ← 10 OCA web addons (self-contained)
├── scripts/                         ← operational scripts (10 shell + 2 Python + 2 plist)
├── prompts/                         ← prompt library
├── tests/                           ← test scripts
└── logs/                            ← local audit logs (git-ignored)
```

**Deviations from spec:**
- `notes/` directory exists (legacy) — not in spec, will be retained
- `templates/` directory exists (legacy CSV location) — content migrated to `csv_templates/`
- `custom_addons_farm/` exists (farm project) — unrelated to FamOil, retained

---

## CONTACTS & ESCALATION

| Role             | Contact                  |
|-----------------|--------------------------|
| Project Owner   | FamOil FTZ               |
| Technical Lead  | aliyuumaru@gmail.com     |
| Escalation      | Stop and report to operator if unsure |

**If Claude is unsure:** STOP. Do not proceed. Report the uncertainty clearly
and wait for operator instruction. Never take a destructive action to resolve ambiguity.

---

## §8 — AI-AGENT OPERATING RULES (WP-GOV-01)

These rules apply to every AI session in this repository. They extend and supplement the governance rules in §5 (CRITICAL RULES) and the CLAUDE.md global rules.

**Rule 1 — Native-first investigation.** Before proposing any custom module or ORM bypass, investigate whether Odoo 17 Community can accomplish the same goal through native configuration (settings, sequences, automated actions, server actions, scheduled actions). Document the investigation result in DECISION_LOG.md before writing any code.

**Rule 2 — OCA-first after native.** If native configuration is insufficient, evaluate relevant OCA modules (check https://github.com/OCA/ repositories for Odoo 17 compatibility) before writing a custom module. Document OCA candidates considered and why they were accepted or rejected in DECISION_LOG.md.

**Rule 3 — No core modification.** Never modify files under `odoo/` (the Odoo core). All customisation goes in `custom_addons/`. If a core behaviour must change, use inheritance (`_inherit`) or monkey-patch with explicit documentation in DECISION_LOG.md.

**Rule 4 — Architectural implications before coding.** Before starting any new custom module or significant extension to an existing one, write the architectural rationale in DECISION_LOG.md (new DEC-xxx entry). Cover: what it does, why no native/OCA alternative was used, the override point, upgrade risk, and known conflicts. Get sponsor acknowledgement before coding.

**Rule 5 — No ORM bypass without documentation.** Raw SQL (`env.cr.execute`) and direct `psycopg2` calls are forbidden except for read-only diagnostic queries or where Odoo ORM cannot perform the operation (e.g., bulk updates that would cause N+1 ORM calls). Any such bypass must be documented in DECISION_LOG.md with the reason.

**Rule 6 — Mandatory automated tests.** Every new custom module must include at least one `unittest` or `pytest` test covering its main enforcement logic. Test files go in `scripts/tests/` (for tooling) or `<module>/tests/` (for Odoo modules). Run tooling tests via `python3 scripts/tests/<test_file>.py` or `python3 -m pytest scripts/tests/`.

**Rule 7 — Regression checks before gov review.** Run `python3 scripts/pre_review_check.py` before every `gov review`. Fix all issues it reports. Never submit a review with pre_review_check failing. When adding a new custom module to `custom_addons/`, also add its name to `CUSTOM_MODULE_NAMES` in `scripts/pre_review_check.py` and update `docs/MODULE_REGISTRY.md` SCR-001 Scope.

**Rule 8 — Multi-scenario acceptance.** For every business rule implemented (validation, constraint, workflow state), test at least two scenarios: (a) the happy path where the rule allows the action, and (b) a violation path where the rule correctly blocks the action. Document both scenarios in IMPLEMENTATION_HISTORY.md.

**Rule 9 — Maintain governance docs.** Every WP that changes code must update `CHANGELOG.md`, `docs/famoil_erp_template/IMPLEMENTATION_HISTORY.md`, and `docs/famoil_erp_template/DECISION_LOG.md` in the same commit. MODULE_REGISTRY.md must be updated for any new or changed module. These are not optional.

**Rule 10 — No live database changes without approval.** Never execute INSERT/UPDATE/DELETE/DROP on the `Famoil` production database without an explicit operator instruction. Diagnostic SELECT queries are allowed. Any proposed live change must be shown to the operator first; run only after explicit confirmation. Take a fresh backup before any mutating command.
