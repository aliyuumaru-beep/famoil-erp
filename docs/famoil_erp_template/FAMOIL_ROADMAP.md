# FamOil ERP Operational Roadmap
Version: 1.5 | Last Updated: 2026-12-18

PURPOSE
This document defines:
	•	the full FamOil ERP implementation roadmap,
	•	operational implementation sequencing,
	•	current completion state,
	•	next implementation priorities,
	•	exact next execution phases,
	•	and implementation continuity guidance for:
	◦	AI agents,
	◦	developers,
	◦	operators,
	◦	and future implementation teams.
This document is the authoritative operational execution roadmap for the FamOil template.

1. PROJECT CONTEXT
PROJECT: | FamOil ERP
INDUSTRY: | Soybean oil processing
PLATFORM: | Odoo 17 Community Edition
PURPOSE: | Reference industrial ERP template for reusable agro-processing ERP deployments.
This is NOT:
	•	a generic ERP implementation,
	•	or a simple Odoo setup.
This is:
	•	process manufacturing ERP,
	•	warehouse-intensive ERP,
	•	costing-sensitive ERP,
	•	traceability-driven ERP,
	•	anti-fraud-focused ERP,
	•	reusable industrial implementation framework.

2. CURRENT IMPLEMENTATION STATUS
Overall status: | Operationally stable core industrial ERP foundation. Restore survivability validated.
Current maturity: | Mid-stage industrial ERP operational maturity. Infrastructure phase complete.
Current strategic priority: | Procurement Maturity & Operational Workflow Expansion.

3. COMPLETED PHASES

PHASE 1 — FOUNDATION
STATUS: COMPLETE / STABLE
Implemented:
	•	Odoo deployment
	•	Inventory app
	•	Manufacturing app
	•	Accounting app
	•	warehouse hierarchy
	•	costing architecture
	•	automated valuation
	•	product categories
	•	repository initialization
	•	governance framework
Outcome: | Stable ERP implementation foundation established.

PHASE 2 — EXTRACTION MANUFACTURING
STATUS: COMPLETE / STABLE
Implemented:
	•	soybean extraction manufacturing
	•	extraction BOMs
	•	byproducts
	•	routing
	•	work centers
	•	warehouse movement logic
	•	costing logic
	•	operation types
Input:
	•	Soybean
Outputs:
	•	Crude Soya Oil
	•	Soya Cake
	•	Production Waste
Outcome: | Industrial extraction flow stabilized.

PHASE 3 — REFINING & PACKAGING
STATUS: COMPLETE / STABLE
Implemented:
	•	refining BOMs
	•	packaging BOMs
	•	tank architecture
	•	consumables
	•	putaway rules
	•	packaging workflows
	•	refining movement architecture
Major issues resolved:
	•	negative quant conflicts
	•	routing conflicts
	•	reservation conflicts
	•	source location conflicts
Outcome: | Industrial refining and packaging flow operational.

PHASE 4 — GOVERNANCE & SURVIVABILITY
STATUS: COMPLETE / OPERATIONAL
Implemented:
	•	branch protection
	•	CI/CD
	•	GitHub Actions
	•	secret scanning
	•	documentation linting
	•	PR governance
	•	backup governance (pg_dump -F c, pg_restore --disable-triggers)
	•	offsite backup automation
	•	launchd scheduling
	•	Google Drive sync
	•	onboarding architecture
	•	decision logs
	•	implementation history
	•	roadmap institutionalization
	•	restore drill governance (scripts/restore_famoil.sh)
	•	restore validation — FULL PASS (Drill 2, 2026-05-28)
Milestone: | v1.5.0-restore-validated
Outcome: | Governance operationally enforced. Production-grade recoverability validated.

4. CURRENT ERP MODULE STATUS

COMPLETE / STABLE
	•	Manufacturing
	•	Inventory
	•	Warehouse architecture
	•	Costing foundation
	•	Extraction
	•	Refining
	•	Packaging
	•	Backup governance
	•	CI/CD governance

PARTIALLY IMPLEMENTED
	•	Procurement
	•	Quality Control
	•	Sales
	•	Maintenance
	•	Fleet
	•	Dispatch
	•	Barcode operations

NOT YET IMPLEMENTED
	•	Advanced KPI dashboards
	•	IoT integration
	•	predictive maintenance
	•	anomaly detection
	•	advanced compliance workflows
	•	industrial analytics

5. COMMERCIAL MVP SCOPE
Commercial MVP requires:

PROCUREMENT
Required:
	•	RFQs
	•	approvals
	•	vendor management
	•	vendor pricing
	•	landed costs
Current status: | PARTIALLY IMPLEMENTED

QUALITY CONTROL
Required:
	•	incoming QC
	•	production QC
	•	finished goods QC
	•	batch traceability
	•	lab workflows
Current status: | PARTIALLY IMPLEMENTED

SALES & FMCG OPERATIONS
Required:
	•	quotations
	•	sales orders
	•	invoicing
	•	receivables
	•	customer pricing
	•	distributor workflows
	•	dispatch validation
Current status: | PARTIALLY IMPLEMENTED

MAINTENANCE
Required:
	•	preventive maintenance
	•	breakdown maintenance
	•	spare parts
	•	maintenance scheduling
Current status: | NOT YET MATURE

FLEET & LOGISTICS
Required:
	•	fleet tracking
	•	dispatch
	•	weighbridge integration
	•	trip monitoring
Current status: | EARLY STAGE

BARCODE & SCANNING
Required:
	•	barcode workflows
	•	warehouse scanning
	•	operational validation
Current status: | NOT YET IMPLEMENTED

UTILITIES & OPERATIONS
Required:
	•	generator tracking
	•	fuel monitoring
	•	utility cost tracking
	•	power monitoring
Current status: | NOT YET IMPLEMENTED

6. EXACT CURRENT IMPLEMENTATION PRIORITY
CURRENT ACTIVE PHASE: | Procurement Maturity & Operational Workflow Expansion
Restore drill: COMPLETE (v1.5.0-restore-validated)
Exact next priority order:
	1	Procurement maturity
	2	Sales workflow maturity
	3	Dispatch & logistics maturity
	4	Maintenance maturity
	5	Barcode & warehouse operations
	6	Off-machine survivability activation [PARTIAL — Docker packaging ✅ v1.17.0; rclone offsite sync pending]
	7	Quarterly restore governance
	8	Multi-template expansion

7. EXACT NEXT PHASE TO EXECUTE
NEXT PHASE: | Procurement Maturity
This is the current highest-priority ERP workflow milestone.
Reason: | Infrastructure and survivability are validated. Commercial MVP requires operational procurement.
Objectives:
	•	RFQ workflow configuration
	•	purchase order approvals
	•	vendor management and pricing
	•	landed cost configuration
	•	procurement traceability validation ✅ (v1.18.0, 2026-11-30 — 10/10 PASS)
Required deliverables:
	•	fully functional purchase workflow
	•	vendor pricing applied to raw material POs
	•	landed cost validated on SoyaBean procurement ✅ (₦848.54/kg AVCO, 2026-11-30)
	•	procurement documentation updated ✅ (IMPLEMENTATION_HISTORY.md v1.18.0)

RESTORE DRILL — COMPLETED (2026-05-28)
Milestone: v1.5.0-restore-validated
RTO: ≈ 43 seconds
Validation: ir_attachment 875/875, PDFs 16/16, 83 modules, 0 errors
See: docs/operations/RESTORE_DRILL.md

8. IMPLEMENTATION PHILOSOPHY
Mandatory principles:
	•	native Odoo first
	•	custom code last
	•	operational realism first
	•	anti-fraud orientation
	•	preserve upgradeability
	•	preserve repeatability
	•	preserve governance continuity
Priority order:
	1	Operational correctness
	2	Inventory integrity
	3	Traceability
	4	Costing accuracy
	5	Automation
	6	UI convenience

9. KNOWN RISKS
Current risks:
	•	off-machine backup sync not yet operationally activated (rclone not installed)
	•	restore process still partially operator-driven
	•	founder dependency
	•	premature multi-template expansion
	•	overengineering risk
	•	operational complexity growth

10. FUTURE DIRECTION
Future expansion targets:
	•	RiceMill template
	•	FeedMill template
	•	PalmOil template
FamOil remains the primary reference implementation until:
	•	commercial MVP stabilizes,
	•	off-machine survivability is fully activated,
	•	operational maturity improves.

11. AI / HUMAN ONBOARDING INSTRUCTIONS
New operators must inspect:
	•	CLAUDE.md
	•	AI_ONBOARDING_V2.txt
	•	PLATFORM_ROADMAP.md
	•	IMPLEMENTATION_HISTORY.md
	•	DECISION_LOG.md
	•	ARCHITECTURAL_PRINCIPLES.md
	•	IMPLEMENTATION_STANDARDS.md
	•	BACKUP_AND_RECOVERY.md
	•	FAMOIL_ROADMAP.md
before implementation work begins.

---

12. GOVERNANCE UPLIFT WORK ITEMS

WP-GOV-01 — Governance Standards Uplift (ERP-AGRO)

Scope:
- CLAUDE.md §8: 10 AI-agent operating rules (native-first investigation, OCA-first, no core modification, architectural implications before coding, no ORM bypass without documentation, mandatory automated tests, regression checks, multi-scenario acceptance, maintain governance docs, no live database changes without approval)
- docs/ODOO17_BREAKING_CHANGES.md: reference catalogue of Odoo 16→17 breaking patterns
- scripts/pre_review_check.py: static pre-review checker (inline imports, create decorator, ACL XML IDs, secrets, Odoo 16→17 version-compat)
- scripts/tests/test_pre_review_check.py: unit tests for the checker (19 cases; all 6 checks covered)
- Governance doc updates: CHANGELOG.md, IMPLEMENTATION_HISTORY.md, DECISION_LOG.md (DEC-017), MODULE_REGISTRY.md, FAMOIL_ROADMAP.md §12

Branch: feat/gov-uplift-erp-agro
Acceptance criteria:
- python3 scripts/pre_review_check.py exits 0 on clean repo
- python3 scripts/tests/test_pre_review_check.py passes all tests (19/19)
- gov verify → READY
Status: IMPLEMENTED (2026-11-25)

---

12b. PROCUREMENT MATURITY WORK ITEMS

WP-PM-01 — Procurement Traceability Validation (ERP-AGRO)
Scope: Record end-to-end procurement traceability validation results for the
  stock_landed_cost_po_check module. Confirm RFQ→PO→Receipt→Landed Cost happy
  path, non-PO receipt block, activity reminder, and landed cost cost absorption
  all work correctly on the live Famoil DB (company FamOil FTZ, id=2).
Deliverables:
  - IMPLEMENTATION_HISTORY.md milestone entry with 10-test validation summary
  - FAMOIL_ROADMAP.md §7 Procurement Maturity objectives tick-off
Status: COMPLETE (2026-11-30 — 10/10 PASS; v1.18.1)

---

13. MANUFACTURING YIELD MATURITY WORK ITEMS

Decision reference: DEC-017

WP-MFG-01 — Batch Yield Log Module (famoil_yield_log) [Option B]
Scope: Build a lightweight custom Odoo module that records actual per-batch
  production inputs and outputs alongside existing MOs. The module does NOT
  change MO creation, completion, or costing flows. It adds a parallel data
  capture layer for yield variance analysis and BOM ratio validation over time.
  Governance pod: ERP-AGRO

Architecture:
  Model: famoil.batch.yield
    - batch_date (Date, required)
    - input_product_id (Many2one → product.product; default SoyaBean)
    - input_qty (Float, required)
    - input_uom_id (Many2one → uom.uom)
    - mo_id (Many2one → mrp.production, optional — link to associated MO)
    - state (Selection: draft / confirmed)
    - notes (Text, optional)
    - line_ids (One2many → famoil.batch.yield.line)
    - Computed: total_output_qty, mass_balance_warning
    Note: per-product yield % is on the LINE model (yield_pct = actual_qty / input_qty * 100),
    not header fields per original spec. Rationale: avoids hardcoding product names; supports
    any stage (extraction/refining/packaging) with arbitrary output products. See DEC-017.

  Model: famoil.batch.yield.line
    - yield_id (Many2one → famoil.batch.yield)
    - product_id (Many2one → product.product, required)
    - actual_qty (Float, required)
    - uom_id (Many2one → uom.uom)
    - yield_pct (Float, computed: uom-converted actual_qty / parent.input_qty * 100;
        output UoM is converted to input UoM via uom_id._compute_quantity before dividing)
    - stage (Selection: extraction/refining/packaging — stored related from header)
    - batch_date, input_qty (stored related fields for pivot/group-by)
    - Constraints: actual_qty > 0; uom_id must be in same category as header input_uom_id

  Views:
    - Form: header (date, stage, input product/qty/uom, MO link, state, notes),
      inline line_ids table (product, actual_qty, uom_id, yield_pct), mass-balance alert
    - Tree/list: reference, batch_date, stage, input_product_id, input_qty,
      total_output_qty, mass_balance_warning, state
    - Pivot: batch_date (row), product_id (col), yield_pct (avg, measure) and
      actual_qty (sum, measure) — enables trend view across batches
    - Action + menu items under Manufacturing > Reporting > Batch Yield:
        Batch Yield Log (header tree) + Yield Analysis (line pivot)

  Business rules:
    - confirmed records are read-only (no edit after confirmation); only MRP Manager
      may reset to draft via action_reset_draft()
    - total output qty warning if sum(uom-converted line actual_qty) > input_qty * 1.02
      (mass balance sanity check — allows 2% tolerance for measurement error)
    - MRP User may delete output lines from DRAFT records; ORM guard blocks deletion
      from CONFIRMED records regardless of ACL (DEC-017-S2)

Deliverables:
  - custom_addons/famoil_yield_log/ (full Odoo module structure)
  - Module installable on live Famoil DB without DB migration risk
  - At least 3 manually entered test batch records on dev DB
  - IMPLEMENTATION_HISTORY.md milestone entry
  - MODULE_REGISTRY.md updated
  - CLAUDE.md updated (module list + current active phase)
  - KNOWN_ISSUES.md updated (KNOWN-GAP-002, KNOWN-GAP-003, KNOWN-GAP-004 added)

Test scenarios (required before gov review):
  TC-1: Create batch record, add 3 output lines, confirm — record locks
  TC-2: Oil yield % computed correctly (actual_qty / input_qty * 100)
  TC-3: Total output > 102% of input → warning displayed (not block)
  TC-4: Optional MO link — record saves with and without MO linked
  TC-5: Pivot view opens; group by date and product renders correctly
  TC-6: Confirmed record — all fields read-only
  TC-7: Draft record — editable, can add/remove lines

Status: COMPLETE — all 7 TCs PASS (v1.19.1, 2026-12-18). TC-5 pivot UAT PASS via
  programmatic JSON-RPC; KNOWN-GAP-002 RESOLVED. PR #23 MERGED 2026-12-18; deployed Hetzner 2026-12-20.

---

WP-MFG-02 — Input-Driven MO Entry Wizard [Option C] — DEFERRED
Scope: A wizard that accepts input qty from the operator, creates and completes
  the MO using actual output quantities recorded after processing, replacing the
  standard output-first MO creation workflow for extraction stage.
Pre-condition: Minimum 20 confirmed WP-MFG-01 yield log records must exist to
  validate default yield estimate pre-fills in the wizard.
Status: DEFERRED — not to be started until WP-MFG-01 is complete and yield data
  threshold is met. DEC-017 governs the sequencing rationale.

---

WP-MFG-03 — Multi-Company famoil_yield_log Migration — NOT STARTED
Scope: Add `company_id` field (Many2one to `res.company`) and an `ir.rule` for
  company-scoped record isolation to both `famoil.batch.yield` and
  `famoil.batch.yield.line`. Required before the `famoil_yield_log` module can
  be deployed in a multi-company Odoo instance or reused in a second-company
  template deployment.
Pre-condition: WP-MFG-01 must be merged and stable on the target DB.
Status: NOT STARTED — do not reuse this module in any multi-company or
  template deployment without completing this work item first.
  See DEC-017-S1 and KNOWN-GAP-004.

END
