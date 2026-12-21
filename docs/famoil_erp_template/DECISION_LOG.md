# FamOil — Decision Log

_Records every major architectural decision, rationale, alternatives, trade-offs, and conditions for revisiting._

---

## DEC-001 — Odoo Community vs Enterprise Edition

**Decision:** Use Odoo 17 Community Edition.

**Rationale:**
- Zero licence cost — critical for a startup agro-processor in Nigeria.
- Community covers all core requirements: Inventory, Manufacturing, Accounting.
- Local technical capacity can support Community without vendor dependency.

**Alternatives Considered:**
- Odoo Enterprise: adds MRP II, maintenance scheduling, quality control, advanced costing. Licensing cost prohibitive at this stage.
- Other ERPs (SAP B1, ERPNext): higher implementation complexity or limited local support.

**Trade-offs:**
- No native Quality module — quality holds must be managed via manual location (QC area) workflows.
- No advanced MRP scheduling (no rough-cut capacity planning).
- No maintenance scheduling module (custom `maintenance_spareparts_v6` used instead).
- Reporting relies on OCA/community PDF report modules.

**Revisit Conditions:**
- When monthly revenue exceeds ₦50M and reporting/compliance needs outgrow Community.
- When a dedicated quality management process is required by a buyer or certification body.

---

## DEC-002 — Work Center Costing vs Advanced Accounting Allocation

**Decision:** Use Odoo work center hourly cost (`costs_hour`) for overhead allocation.

**Rationale:**
- Native Odoo mechanism — no custom development required.
- Cost per operation is automatically posted to WIP account when manufacturing orders are validated.
- Straightforward to configure and explain to plant operators.

**Alternatives Considered:**
- Manual journal entry overhead allocation (monthly overhead spread).
- Activity-based costing via analytic accounts.
- Odoo Enterprise manufacturing workcenter with detailed cost components.

**Trade-offs:**
- `costs_hour` is a flat rate — does not separate labour, electricity, depreciation.
- Rate must be manually updated when actual costs change (no automatic variance tracking).
- Over/under absorption of overhead is not automatically detected.

**Work Center Rates (current):**

| Section  | ₦/hr   | Basis (assumed)      |
|---------|-------|---------------------|
| Cleaning  | 15,000 | Labour + utilities  |
| Extrusion | 45,000 | Machine + electricity |
| Pressing  | 75,000 | High-power equipment |
| Filtration| 20,000 | Labour + filter costs |
| Packaging | 12,000 | Labour              |

**Revisit Conditions:**
- When actual plant cost data (payroll, utility bills, depreciation schedule) is available for proper rate validation.
- If variance between standard and actual cost exceeds 10% consistently.

---

## DEC-003 — FIFO vs Average Costing for Finished Goods

**Decision:** Finished Goods (Crude Soya Oil, Soya Cake, SoapStock) use FIFO. Raw Materials (SoyaBean) use Average Cost.

**Rationale:**
- FIFO for finished goods: accurately reflects the cost of oldest stock, important for food/agro products with perishability.
- Average for raw materials: SoyaBean is purchased in bulk at varying seasonal prices — average cost smooths volatility and is simpler to reconcile.

**Alternatives Considered:**
- Standard cost: requires setting and maintaining standard rates — too rigid for commodity inputs with price volatility.
- FIFO for raw materials: would create many small valuation layers with each purchase, complex to manage without dedicated purchasing team.

**Trade-offs:**
- FIFO finished goods requires accurate lot/serial tracking if individual batches need individual cost tracing.
- Average cost for SoyaBean means a sudden large purchase at a different price immediately changes the cost basis for all subsequent production.

**Revisit Conditions:**
- If auditors or investors require standard costing for budget variance analysis.
- When purchasing volume is large enough to justify per-lot cost tracking.

---

## DEC-004 — Internal Tank Locations vs Virtual Locations for Oil Storage

**Decision:** Crude oil tanks (Tank 1, Tank 2) and filtered oil tanks are modelled as **internal stock locations** under FamOilWH/Stock.

**Rationale:**
- Internal locations carry real inventory value and appear in stock reports.
- Physical tanks are real assets holding real product — not a virtual concept.
- Allows tank-level stock visibility (how many litres in Tank 1 vs Tank 2).
- Transfer between tanks is tracked as an internal transfer with full audit trail.

**Alternatives Considered:**
- Virtual locations: appropriate for theoretical quantities (e.g., in-transit), not for physical tanks.
- Single "Crude Oil" location: simpler but loses per-tank traceability.

**Trade-offs:**
- Requires internal transfers to move product between tanks — adds operational steps.
- Tank capacity enforcement is not native in Odoo Community — requires custom module (`stock_crude_oil_tank_restriction`).

**Revisit Conditions:**
- If tanks are sold or decommissioned.
- If a third tank is added — simply add a new child location under CW/Stock.

---

## DEC-005 — Byproduct Cost Share Strategy

**Decision:** SoapStock assigned 5% cost share; Soya Cake assigned 35% cost share; Production Waste 0%.

**Rationale:**
- Soya Cake is the highest-volume co-product (840 kg per batch) and has commercial value (₦750/kg list price). Capturing 35% of cost reflects its economic significance.
- SoapStock (10 kg) has commercial value but lower volume — 5% cost share is appropriate.
- Production Waste has no economic value and is disposed — 0% prevents artificial cost inflation.
- The 60% residual to Crude Soya Oil reflects that it is the primary intended output.

**Alternatives Considered:**
- Net realisable value (NRV) method: allocate cost based on relative selling prices. More accurate but requires stable, reliable selling prices.
- All cost to main product (0% byproduct share): simpler but overstates Crude Soya Oil cost and understates byproduct profitability.
- Physical quantity method: allocate by kg weight. Would give Soya Cake 84% of cost — misrepresents economics.

**Trade-offs:**
- Current percentages are estimates — not derived from NRV analysis.
- If SoapStock selling price rises significantly, its 5% share may understate its cost basis.

**Revisit Conditions:**
- When stable selling price data is available → recalculate using NRV method.
- Annually, when cost and price data is reviewed.

---

## DEC-006 — 3-Step Inbound / 3-Step Outbound for FamOilWH

**Decision:** FamOilWH configured for 3-step inbound (Input → QC → Stock) and 3-step outbound (Pick → Pack → Ship).

**Rationale:**
- Inbound 3-step allows for quality inspection of incoming SoyaBean before it enters RM Warehouse.
- Outbound 3-step supports picking from storage, packing into final containers, then dispatching.
- Appropriate for a plant with dedicated QC and packaging stages.

**Alternatives Considered:**
- 1-step inbound: receive directly into stock. Simpler but no QC gate.
- 2-step inbound: receive then put away. No explicit QC.

**Trade-offs:**
- More transfer operations per shipment — requires disciplined scan/confirm workflow.
- Operators need training on the 3-step process to avoid skipping steps.

**Revisit Conditions:**
- If QC is handled entirely offline (paper-based) and the Odoo step adds no value.
- If throughput speed is more critical than traceability.

---

## DEC-007 — Custom Module for Tank Restriction vs Configuration-Only Approach

**Decision:** Build a custom module (`stock_crude_oil_tank_restriction`) to enforce product restrictions on tank locations.

**Rationale:**
- Odoo Community has no native "location-product restriction" feature.
- Without enforcement, operators could accidentally store wrong products in crude oil tanks, contaminating batch integrity.
- A light Python override on `button_validate` is low-risk and low-maintenance.

**Alternatives Considered:**
- Training-only: rely on operator discipline. Rejected — human error risk is too high.
- Putaway rules: Odoo putaway rules suggest destination but do not block wrong products.
- Odoo Enterprise: has more advanced quality/restriction features, not available in Community.

**Trade-offs:**
- Custom code adds a maintenance burden when Odoo upgrades.
- Lookup by name is slightly slower than hardcoded IDs (negligible in practice).

**Revisit Conditions:**
- On Odoo version upgrade — test that `button_validate` override is still compatible.
- If additional location restrictions are needed (e.g., Soapstock Tank) — extend the same module.

---

## DEC-008 — Per-Component Source Location: Rank 1 (Parent + child_of) vs Custom Module

**Decision:** Use **Rank 1 — parent location + child_of semantics** as the primary approach for component sourcing. A custom module overriding `_get_move_raw_values` is deferred.

**Context:**
Odoo 17 Community (and Enterprise) does not support per-BOM-line source locations natively. `mrp.bom.line` has no `location_id` field at either the ORM or DB level. The OCA module `mrp_bom_location` exists for 16.0 and 18.0 but not 17.0, and was informational-only (no `_get_move_raw_values` override) even where available.

**Rationale:**
- Setting the MO source location to the parent `Famoil/Stock` causes Odoo's `stock.quant._gather` to use `child_of` semantics — components are reserved from whichever child location they physically reside in.
- This achieves the functional outcome (each component reserved from its correct physical location) with zero custom code.
- Physical stock discipline + putaway rules enforce correct product placement, making the parent-location approach reliable in practice.

**Alternatives Considered:**
- Custom module overriding `_get_move_raw_values` to inject `location_id` per BOM line: correct and explicit, but requires ~80 lines of Python + upgrade maintenance.
- Setting source directly at MO level (override per MO): manual, does not scale, defeats BOM automation.
- OCA `mrp_bom_location` for 17.0: does not exist as of 2026-05.

**Trade-offs:**
- Rank 1 relies on physical stock discipline — if wrong products are placed in wrong locations, Odoo will still reserve them.
- No hard BOM-level enforcement: an operator who manually adjusts source on the MO can break routing.
- Does not support a scenario where two storable components of the same product reside in different child locations and must each be taken from specific ones.

**Revisit Conditions:**
- If a future BOM requires two components of the same product sourced from different specific child locations.
- If regulatory audit requires a traceable BOM-to-location linkage on every transaction.
- When implementing for a client with low stock discipline — the custom `_get_move_raw_values` module becomes justified.

---

## DEC-009 — Putaway Rules for Manufacturing Output Routing

**Decision:** Configure `stock.putaway.rule` (product × parent location → specific child location) for all manufacturing outputs, rather than setting child location directly on operation type destination.

**Rationale:**
- `mrp.bom.byproduct` has no `location_id` field — byproducts always go to the same destination as the main product.
- Setting operation type destination to a product-specific child location (e.g., Crude Oil Tank 1) would also route byproducts (e.g., Soya Cake, SoapStock) there — incorrect.
- Setting destination to parent `Famoil/Stock` and using putaway rules gives each output (main product and all byproducts) its own correct child destination independently.

**Putaway rules configured (all trigger on arrival at Famoil/Stock, id=152):**

| Product | Destination |
|---|---|
| Crude Soya Oil | Crude Oil Tank 1 |
| Refined Soya Oil | Refined Oil Tank 1 |
| SoapStock | Soapstock Tank |
| Soya Cake | FG Warehouse |
| Refined Soya Oil 5L | FG Warehouse |
| Refined Soya Oil 25L | FG Warehouse |

**Alternatives Considered:**
- Destination = child location on operation type: works for single-output BOMs; breaks for multi-output BOMs with byproducts.
- Custom override of byproduct destination via Python: possible but higher complexity than putaway rules.

**Trade-offs:**
- Putaway rules are a soft routing mechanism — they apply when a product *arrives* at a location, but do not prevent manual overrides.
- If a new product is added to a BOM without creating its putaway rule, it will land in the parent `Famoil/Stock` without further routing — silent failure.

**Revisit Conditions:**
- When adding a new BOM or byproduct: **always** check if a putaway rule exists for the new product.
- If a product needs to route to different destinations depending on production context (e.g., grade A vs grade B output) — putaway rules cannot handle this; a custom override or split BOM is required.

---

## DEC-011 — Backup Format: PostgreSQL Custom Format (-F c) over Plain Text (-F p)

**Decision:** Migrate backup from `pg_dump -F p` (plain text, `Famoil.sql`) to
`pg_dump -F c` (custom format, `Famoil.dump`). Restore via `pg_restore --disable-triggers`.

**Rationale:**
- Plain format restore produced circular FK violations between `account_move` and
  `ir_attachment`, leaving all 875 attachment records unrestored (Drill 1 — 2026-05-28).
- Custom format with `pg_restore --disable-triggers` disables FK constraint triggers
  during data load, fully resolving the circular dependency.
- Custom format is also self-compressed (~6MB vs ~17MB plain), restores in parallel
  (`-j 4`), and supports selective table restoration.

**Trigger:**
Restore Drill 1 failure — `ir_attachment` 0/875 recovered. Root cause: plain pg_dump
COPY ordering conflict. Decision made immediately after root cause was confirmed.

**Validation:**
Restore Drill 2 — FULL PASS: `ir_attachment` 875/875, PDFs 16/16, images 844/844,
PDF served via Odoo `/web/content` HTTP 200. RTO ≈ 43 seconds.

**Alternatives Considered:**
- Keep plain format, strip `\restrict` and use `ON_ERROR_STOP=0`: produces FK errors,
  ir_attachment remains empty, attachments inaccessible. Rejected.
- Use Odoo web backup ZIP (dump.sql + filestore): same FK ordering issue, and ties
  restore to Odoo web interface. Rejected.
- Restore with `SET session_replication_role = 'replica'`: equivalent to
  `--disable-triggers` but more obscure and harder to document. Deferred.

**Trade-offs:**
- `.dump` files require `pg_restore` (not `psql`) — operators must use
  `scripts/restore_famoil.sh` rather than raw psql commands.
- `--disable-triggers` requires `odoo` PostgreSQL user to be superuser (confirmed).
- Parallel restore (`-j 4`) opens multiple connections — fine for local Mac, review
  if moving to resource-constrained server.

**Revisit Conditions:**
- If `odoo` PostgreSQL role is ever downgraded from superuser — use
  `SET session_replication_role = 'replica'` as an alternative.
- If backup storage cost becomes significant — custom format is already compressed;
  consider archiving older backups.
- On Odoo major version upgrade — re-run restore drill to confirm format compatibility.

---

## DEC-010 — Separate Operation Types per Manufacturing Stage

**Decision:** Create three distinct operation types (Extraction Manufacturing, Refining Manufacturing, Packaging Manufacturing) rather than using a single shared "Manufacturing" operation type for all stages.

**Rationale:**
- Each stage has different source and destination locations — a single operation type cannot carry three different source/destination pairs.
- Separate operation types allow stage-specific sequence numbering (MO references), role-based access (different operators can be granted access to different operation types), and independent scheduling.
- Stage-level visibility in the Manufacturing menu (filter by operation type) is more useful than filtering by product.

**Alternatives Considered:**
- Single Manufacturing operation type: simpler, but source/destination must be set manually on every MO — error-prone.
- Two operation types (Extraction vs Refining+Packaging): slightly fewer operations to manage, but loses Packaging-specific visibility and FG Warehouse destination separation.

**Trade-offs:**
- Three operation types means three places to check/update if warehouse topology changes.
- Sequence number pools are separate — MO references (e.g., WH/MO/00001) are not contiguous across stages.

**Revisit Conditions:**
- If a fourth manufacturing stage is added (e.g., blending, flavouring) — create a fourth operation type.
- If the business wants unified MO numbering across all stages — merge operation types and manage source/destination at MO level.

---

## DEC-012 — Governance Onboarding: ERP-AGRO Pod Configuration

**Decision:** Onboard the FamOil ERP repository to the Software Factory Governance engine under pod `ERP-AGRO` with `.governance.json` configuration, `gov_bootstrap.sh` hooks, and G1/G2/G3 CI gates.

**Date:** 2026-11-18

**Status:** COMPLETE — delivered in `feature/docker-migration` branch as a prerequisite for DEC-014.

**Rationale:**
- SPEC-GOV-ENF-001 requires all `aliyuumaru-beep` repositories to be onboarded before code changes.
- ERP-AGRO pod covers all Odoo agro-processing ERP instances (FamOil, future templates).
- Briefing docs confirmed: CLAUDE.md, FAMOIL_ROADMAP.md, PLATFORM_ROADMAP.md, KNOWN_ISSUES.md, DECISION_LOG.md.

**Revisit Conditions:**
- If a second ERP-AGRO template diverges significantly — consider a sub-pod or separate `.governance.json`.

---


## DEC-013 — Credit Limit Enforcement: base.automation vs Custom Module

**Decision:** Implement Sahad Oil Traders credit limit enforcement using native `res.partner.credit_limit`, `use_partner_credit_limit`, and a `base.automation` server action triggered on SO confirmation — no custom Python module.

**Rationale:**
- Odoo 17 Community exposes `credit_limit` and `use_partner_credit_limit` fields natively on `res.partner` (from `account` module).
- `partner.credit` (outstanding receivables) is also native — no custom aggregation needed.
- `base.automation` with a Python code action can raise `UserError` to block SO confirmation, matching Enterprise behaviour.
- The enforcement accumulates three exposure components: (1) unpaid invoices, (2) confirmed unfulfilled SOs, (3) current SO — giving accurate total credit exposure.

**Alternatives Considered:**
- Custom module (e.g., `sale_partner_credit_limit`): full OCA module exists but adds upgrade risk and dependency.
- Manual process (alert only, no block): unreliable — operators can miss warnings.
- OCA `sale_credit_limit` module: not verified for Odoo 17 Community at time of decision.

**Trade-offs:**
- `base.automation` code runs in superuser context — no per-user bypass. Cannot distinguish between "approved override" and "normal confirmation".
- If credit limit needs to be raised mid-session, a manager must update the partner record directly.
- No warning-only mode — enforcement is hard block only.

**Validation:** Tested 2026-06-04. Test B (10 units, ₦1.3M < ₦1.5M limit): CONFIRMED. Test A (12 units, ₦1.56M + ₦1.3M pending): BLOCKED with full ₦ breakdown message.

**Revisit Conditions:**
- If a manager override workflow is needed — consider custom module with approval mechanism.
- If Sahad adds a second partner contact requiring separate credit tracking — review partner hierarchy.

---

## DEC-014 — Docker Containerisation for FamOil ERP (SPEC-DOCKER-01)

**Decision:** Package the FamOil Odoo 17 ERP as a portable Docker image containing the Odoo application, all custom addons, and all OCA web addons, with a docker-compose stack (Odoo + PostgreSQL 16) for one-command deployment on any Linux/cloud host.

**Date:** 2026-11-18

**Rationale:**
- Current deployment is macOS-local — tied to a single machine. Hardware failure means downtime until a new machine is manually configured.
- Docker encapsulates Odoo, Python dependencies, and all addons into one image. Combined with a DB dump + filestore archive, the entire ERP can be restored on any Docker-capable host (Linux VPS, cloud VM, on-premise server) in minutes.
- Provides a clean migration path to production cloud hosting (AWS EC2, DigitalOcean, Hetzner) without bespoke setup.
- Directly addresses the top platform risk: "off-machine backup sync not yet operationally activated" (PLATFORM_ROADMAP.md § 10).
- Aligns with FAMOIL_ROADMAP Priority 5 (Off-machine survivability) and closes the macOS-only deployment constraint.

**Scope of work (SPEC-DOCKER-01):**
1. `docker/Dockerfile` — Odoo 17 image with custom_addons + OCA web addons baked in.
2. `docker/docker-compose.yml` — Full stack: Odoo service + PostgreSQL 16, named volumes.
3. `docker/odoo.conf` — Odoo configuration tuned for Docker (workers, paths, DB host).
4. `docker/.env.example` — Environment variable template (DB credentials, admin password, host port).
5. `docker/oca_addons/` — The 10 OCA web addons used by FamOil copied into the repo for self-contained build context.
6. `scripts/export_for_docker.sh` — Exports `Famoil` DB (pg_dump custom format) + filestore as a dated archive.
7. `scripts/import_to_docker.sh` — Imports DB + filestore archive into a running Docker stack.
8. `docs/deployment/DOCKER_MIGRATION.md` — End-to-end migration and operations guide.
9. `scripts/docker_smoke_test.sh` — Acceptance gate script: starts the stack, verifies TCP port
   connectivity + werkzeug HTTP service log entry, records a dated PASS. Added during implementation
   to close the acceptance loop on deliverable 8 (G3-F7, 2026-11-18).
10. `docker/entrypoint-wrapper.sh` — Injects `ADMIN_PASSWD` from `.env` into `odoo.conf` at
    container start (kept out of the baked image for security).

**OCA addons included (10 modules from /Users/aliyuumaru/OdooFolder/oca_web):**
`web_responsive`, `web_environment_ribbon`, `web_notify`, `web_refresher`,
`web_theme_classic`, `web_dialog_size`, `web_m2x_options`, `web_pivot_computed_measure`,
`web_search_with_and`, `web_remember_tree_column_width`

**Alternatives Considered:**
- Bare-metal Linux migration (no Docker): eliminates portability — still tied to one machine's OS/dependencies.
- Odoo.sh (Odoo SaaS): subscription cost; loses local control; OCA addons not supported out of the box.
- Docker Swarm / Kubernetes: overkill for single-instance ERP at this scale.

**Trade-offs:**
- OCA addons committed into `docker/oca_addons/`: increases repo size (~5–10 MB). Benefit: fully self-contained build — no external dependency at build time.
- Addons baked into image: image must be rebuilt when addons change. Acceptable — addons change rarely.
- DB and filestore are NOT inside the image — they live in Docker named volumes and in separate export archives. Correct separation: application vs data.

**Security:**
- DB credentials go in `.env` (never committed). `.env.example` committed with placeholder values only.
- PostgreSQL exposed on internal Docker network only — port 5432 not bound to host.
- Admin password via `.env` / `odoo.conf` — not hardcoded in image.

**OCA sudo() calls — Accepted for all three modules (G3-C1 extended, 2026-11-19):**
Three OCA addons use `ir.config_parameter.sudo()` for read-only UI preference lookups:
- `web_dialog_size/models/ir_config_parameter.py:13` — reads `web_dialog_size.default_maximize` (boolean)
- `web_environment_ribbon/models/web_environment_ribbon_backend.py:17,31,32` — reads `ribbon.name`, `ribbon.color`, `ribbon.background_color` (UI display strings)
- `web_m2x_options/models/ir_config_parameter.py:17` and `ir_http.py:8` — reads M2x field option keys (UI behaviour booleans)

Acceptance rationale for all five locations: (a) all calls are read-only (`get_param` / `search_read`);
(b) all return UI preference values, not sensitive data; (c) no code path leads to credentials, PII,
or financial records; (d) this is an established OCA community pattern used across hundreds of modules.
No data is written or escalated. Named owner: Aliyu Umaru.

**Accepted Risk — admin_passwd plaintext in running container (G3-BC-01, 2026-11-19):**
`docker/entrypoint-wrapper.sh` writes `admin_passwd` in plaintext to `/etc/odoo/odoo.conf` inside
the running container at startup. This is an inherent trade-off of runtime credential injection
without a secrets-management layer (Vault, Kubernetes secrets, etc.). Named owner: Aliyu Umaru.
Mitigations documented in `docs/deployment/DOCKER_MIGRATION.md §Part 4 ⚠ WARNING`: restrict
Docker socket access to trusted operators; never `docker commit`, `docker cp`, `docker export`, or
`docker exec cat /etc/odoo/odoo.conf` on a live stack. Revisit with Vault integration if the
stack is ever multi-tenant or multi-operator.

**Accepted Risk — Floating Image Tags:**
`FROM odoo:17.0` and `image: postgres:16` use floating tags. This is the standard operator-maintained pattern for a single-instance local deployment. The risk is acknowledged and documented: `docs/deployment/DOCKER_MIGRATION.md` §Part 4 item 7 gives the inspection command and requires the operator to pin digests before the first production (network-exposed) deployment. Named owner: Aliyu Umaru. This record satisfies the G1 condition (round 5, 2026-11-18) requiring the trade-off to be explicitly logged.

**Revisit Conditions:**
- When scaling beyond a single Odoo instance — revisit with Kubernetes or Docker Swarm.
- When moving to Odoo Enterprise — base image changes; addons path may differ.

**Amendment — DEC-019 (2026-12-21, E4 deviation accepted by sponsor Aliyu Umaru):**
The self-contained-image guarantee is partially superseded for compose deployments. The
`docker/docker-compose.yml` now uses a bind mount `${CUSTOM_ADDONS_DIR:-../custom_addons}:
/mnt/extra-addons:ro`; production hosts must set `CUSTOM_ADDONS_DIR` in `.env`. Plain
`docker run` (non-compose) still uses the image's COPYed addons. The Dockerfile `COPY
custom_addons/ /mnt/extra-addons/` and `chown` are retained as a fallback for non-compose
use; in compose deployments they are shadowed by the bind mount (documented as dead weight
in DEC-019). See DEC-019 for root cause and rollback procedure.

---

## DEC-015 — `.gitignore` Layering Guard for `custom_addons/nadf_*`

**Decision:** Add a `.gitignore` rule to prevent NADF-pod modules from being accidentally committed into the FamOil (`ERP-AGRO`) repository.

**Date:** 2026-06-22 (backfilled per G3-E1 finding, 2026-11-18)

**Rationale:**
- NADF ERP modules (`nadf_*`) belong in the `nadf_erp` repository (POD-NADF), not in `famoil-erp`. Accidental staging can occur when both repos share paths on the developer's machine.
- The layering guard rule (`custom_addons/nadf_*`) prevents `git add .` from pulling in stray NADF files. It was added manually on 2026-06-22 (commit annotation "M-C 2026-06-22") as a low-friction safeguard.
- G3 review (round 1, 2026-11-18) flagged the absence of a decision log entry (E1 — scope outside DEC-014). This entry closes that gap.

**Scope:** One `.gitignore` pattern — no code change.

**Revisit Conditions:**
- If NADF modules are ever intentionally merged into this repo (unlikely — different pod, different client).

---

## DEC-016 — Landed Cost Enforcement Module: `stock_landed_cost_po_check`

**Decision:** Implement landed cost controls as a custom Odoo module rather than via pure configuration: (1) block landed cost validation if any linked receipt was not created from a Purchase Order; (2) schedule an automated activity reminder on every validated SoyaBean receipt to prompt landed cost entry within the same accounting period.

**Date:** 2026-05-27 (backfilled from MODULE_REGISTRY — DEC number assigned 2026-11-20 when DEC-012 was reassigned to governance onboarding)

**Status:** COMPLETE — `custom_addons/stock_landed_cost_po_check` v17.0.1.0.0 live.

**Rationale:**
- Odoo 17 Community has no native "PO-only receipt" gate on landed costs. Manual enforcement would be error-prone in a high-volume agro-processing operation.
- Activity reminders ensure procurement staff enter landed costs (Hexane transport, inbound freight) promptly, keeping COGS accurate for the period.
- A minimal module override on `stock.landed.cost.button_validate()` is the lowest-friction implementation — no UI changes, no new models.

**Alternatives Considered:**
- Configuration-only (no module): no mechanism to enforce PO linkage gate in Community edition.
- Scheduled job / server action: harder to surface a clear `UserError` message at the right moment.

**Trade-offs:**
- `button_validate` override requires testing after every Odoo upgrade (upgrade risk: LOW — constraint logic is simple).

**Revisit Conditions:**
- If Odoo adds a native landed cost / PO linkage gate in a later Community version.
- If the automated activity reminder causes notification fatigue — consider a cron-based consolidation instead.

---

## DEC-017 — Input-First Manufacturing: Batch Yield Log (Option B) + Input-Driven MO Wizard (Option C, deferred)

**Decision:** Implement batch yield tracking as a lightweight custom module (`famoil_yield_log`, Option B) on the current build. An input-driven MO entry wizard (Option C) is explicitly queued as the follow-on work item once sufficient yield data has been gathered to validate yield ratios.

**Date:** 2026-12-17

**Status:** COMPLETE — MERGED PR #23 2026-12-18; deployed Hetzner 2026-12-20 (DEC-019 bind-mount fix 2026-12-21) — WP-MFG-01 (Option B) built, 41 tests PASS. TC-5 (pivot UAT) PASS — programmatic UAT via JSON-RPC against local Famoil DB, 2026-12-18. KNOWN-GAP-002 RESOLVED. WP-MFG-02 (Option C) deferred.

**Context — the problem:**
Odoo standard MRP is output-first: you specify how many units to produce and the BOM back-calculates component consumption. In process manufacturing (soybean extraction), the real-world workflow is input-first: a fixed batch of soybeans enters the press; actual crude oil yield, cake yield, and waste are only known after the run. The BOM ratio (14% oil yield from mass) is a prediction that varies with seed moisture, variety, press efficiency, and operator skill. Without capturing actual per-batch data, the BOM ratio cannot be validated or improved over time.

**Option B — Batch Yield Log (`famoil_yield_log`):**
A new Odoo model (`famoil.batch.yield`) records actual inputs and outputs for each production batch alongside the existing MO. It does not change the MO creation or completion workflow. It adds:
- One record per batch: date, input product, input qty, optional MO link
- One line per output: product, actual qty, computed yield %
- Pivot / list view for trend analysis
- No change to Odoo standard manufacturing or costing flows

**Option C — Input-Driven MO Entry Wizard (deferred to WP-MFG-02):**
A wizard where the operator enters input qty → records actual outputs after processing. The wizard creates and validates the MO in the background using actual quantities. Depends on Option B data accumulation to validate default estimates.

**Rationale for sequencing B before C:**
- Option B adds tracking without changing any workflow — lowest risk.
- Option C changes the MO entry surface — requires knowing what a "good" yield looks like before the wizard's pre-fills are trusted.
- Doing B first gives the data to validate C's estimates before C is built.

**Alternatives Considered:**
- Option A only (procedure change, no code): no data accumulates; yield drift is invisible.
- Option C before B: no baseline data to validate wizard estimates; risk of mis-recording MOs.
- Native Odoo analytics: no batch yield tracking exists in Community or Enterprise.

**Trade-offs:**
- Yield records and MO records are loosely coupled (optional MO link). Tight coupling deferred.
- Yield % calculations are informational only — they do not update the BOM automatically. BOM updates remain a deliberate operator decision.
- Pivot analysis depends on consistent data entry discipline by plant operators.

**Scoping note — no `company_id` field (DEC-017-S1):**
Omission of a `company_id` field on `famoil.batch.yield` and `famoil.batch.yield.line`
is a deliberate scoping decision for FamOil's current single-company deployment. All yield
records are implicitly under FamOil FTZ (id=2). Multi-company template use would require
a migration to add `company_id`, a default, and an `ir.rule` for record isolation.
This gap is documented in `docs/MODULE_REGISTRY.md` (famoil_yield_log entry) and in
KNOWN_ISSUES.md under template limitations.

**Scoping note — MRP User unlink on output lines (DEC-017-S2, updated):**
As of v1.19.0, `ir.model.access.csv` grants `perm_unlink=1` to `mrp.group_mrp_user` on
`famoil.batch.yield.line`. MRP Users may therefore delete output lines from draft records.
Confirmed-record protection is enforced at the ORM level in `FamOilBatchYieldLine.unlink()`,
which raises `UserError` for any line whose parent yield header is in state 'confirmed',
regardless of the ACL unlink bit. This two-layer approach (ACL allows unlink; ORM blocks
it on confirmed parents) lets plant operators correct mistakes on draft records without
escalating to a manager, while still guaranteeing that confirmed yield data cannot be
silently altered by any user.
Note: v1 has no `mail.thread` tracking on these models, so there is no automatic change
history (KNOWN-GAP-003). The control here is state-gated deletion, not logged changes.

**Scoping note — MRP User unlink on yield HEADERS (DEC-017-S2a):**
The ACL keeps `perm_unlink=0` for `mrp.group_mrp_user` on `famoil.batch.yield` (the header
model). MRP Users cannot delete yield header records in any state. Only Manufacturing Managers
(perm_unlink=1) may delete header records, and only after resetting a confirmed record to
draft first. This prevents accidental or unauthorised erasure of yield history.
Note: MRP Users CAN delete output LINES from DRAFT records (DEC-017-S2 updated in round 19;
`perm_unlink=1` on `famoil.batch.yield.line` for `mrp.group_mrp_user`). The ORM guard in
`FamOilBatchYieldLine.unlink()` enforces the confirmed-state block independently of the ACL,
so the two-layer design protects confirmed data while allowing draft line correction.

**Menu visibility note (DEC-017-T2):**
`famoil_yield_log` menu items are parented under `mrp.menu_mrp_reporting` (Odoo core).
Verified 2026-12-18: `mrp.menu_mrp_reporting` has no `groups=` attribute in Odoo 17 Community
(`odoo/addons/mrp/views/mrp_views_menus.xml`). Menu visibility is therefore controlled by the
ACL alone (`ir.model.access.csv`). MRP Users who have read access to `famoil.batch.yield`
will see the Batch Yield menu. No additional menu group configuration is required.

**Security note — ORM manager gate for state→draft (DEC-017-T1, resolved):**
As of round-6 (2026-12-18), the `write()` override on `famoil.batch.yield` enforces
`mrp.group_mrp_manager` for the state→draft transition at the ORM level (not only in
`action_reset_draft()`). Direct ORM `write({'state': 'draft'})` by a non-manager now
raises `UserError`. This closes the previously documented XMLRPC bypass risk.
Tests: `test_confirmed_header_allows_state_to_draft_for_manager` (manager succeeds),
`test_mrp_user_cannot_reset_draft_via_orm` (non-manager blocked).

**UoM validity note (DEC-017-U1 — updated v1.19.0):**
As of DEC-017-V5, `yield_pct` and `total_output_qty` (mass balance) now convert output
quantities to the input UoM via `uom_id._compute_quantity(actual_qty, input_uom_id)` before
computing percentages. Same-category conversions (e.g., grams to kg) are handled correctly.
The `@api.constrains('uom_id', 'yield_id')` on lines rejects cross-category entries
(e.g., bottles against kg) unless `uom_id` is left blank. For packaging stage:
- If output `uom_id` is left blank, `actual_qty` is used as-is (dimensionless); the computed
  yield % is a unit count relative to kg input, not a mass yield — meaningful only as a
  throughput ratio, not a mass balance.
- An onchange warning reminds operators of this when stage='packaging' is selected.
- The `_check_uom_category` constraint prevents mixing weight and unit categories at save time.
Remaining limitation: packaging lines with blank `uom_id` can still produce a meaningless
mass-balance warning. This is deferred to WP-MFG-02.

**Pivot aggregation (DEC-017-U1 addendum — v1.19.1):**
`yield_pct` uses Odoo's default Float `group_operator` (`sum`). Within a single batch, the
sum of per-line yield percentages equals the batch's total output as a fraction of batch input,
which is correct. When the pivot groups across multiple batches (e.g., by stage or date), the
aggregate is the sum of fractions across batches — meaningful as a cumulative yield indicator
but not as "average batch yield." For cross-batch average batch yield, use the header model's
`total_output_qty / input_qty` ratio via a custom measure.

**OCA module check (DEC-017-V1):**
Before building `famoil_yield_log`, available OCA Manufacturing add-ons were reviewed for
existing yield/batch-capture functionality. No OCA module in the community catalogue covers
input-first batch yield logging with per-output-line tracking and confirmation lock-down at
the level required for FamOil's audit trail. Custom development was therefore justified.

**Spec vs build deviations (DEC-017-V2):**
The original WP-MFG-01 spec included items revised during implementation:
1. **Tree columns**: spec mentioned yield % columns in the header tree; the implemented header
   tree shows `total_output_qty` and `mass_balance_warning`. Per-output yield % sits on the
   lines tree and pivot — a deliberate UX simplification.
2. **SoyaBean default on `input_product_id`**: not hard-coded; hardcoding a product ID breaks
   template portability (see DEC-017-S1 on replicability gap).
3. **Known issues added**: KNOWN-GAP-002 (TC-5 pivot not UI-tested — RESOLVED 2026-12-18),
   KNOWN-GAP-003 (no reset-to-draft audit trail — deferred to WP-MFG-02), and KNOWN-GAP-004
   (no company_id/ir.rule — deferred to WP-MFG-03) were added during WP-MFG-01.
These are minor UX and architecture trade-offs; no functional requirement was dropped.

**E1 out-of-scope items acknowledged (DEC-017-V3):**
Four items included in WP-MFG-01 commits under the E1 label:
1. `scripts/backup_famoil.sh` hardcoded `/Users/mac/` paths → `${HOME}/...` (prerequisite for
   the pre-install backup mandated by governance rule 5).
2. `CLAUDE.md` start-command `--addons-path` missing `odoo/addons` (required to run the test suite).
3. `backups/BACKUP_MANIFEST.md` refreshed after the pre-install backup run (famoil_20261217_2005).
4. `scripts/pre_review_check.py` `check_acl_xml_ids()`: added `CROSS_MODULE_PREFIXES` skip to
   suppress false-positive "group ref not found" errors for cross-module ACL refs (mrp.*, base.*,
   etc.). This is a governance-tooling change (OQ-GOV-04 partial fix) bundled to unblock the
   pre_review_check gate for `famoil_yield_log`. See DEC-018 OQ-GOV-04 note for residual gap.
All four are low-risk corrections. Acknowledged here as WP-MFG-01 collateral E1 items.

**Note on DEC-017 sub-note numbering (DEC-017-V4 gap):**
DEC-017-V4 was reserved for a "pre-gate deployment sequence" record that the
governance classifier blocked from being written during the review cycle. The V4 label
is intentionally absent; it was never published. Numbering continues at V5.
Renumbering retrospectively is not done to preserve the references already cited in
CHANGELOG and G-review reports.

**Data validation constraints (DEC-017-V5):**
As of v1.19.0 (2026-12-18), server-side constraints were added:
- `@api.constrains('input_qty')` on header: raises `ValidationError` if `input_qty <= 0`.
- `@api.constrains('actual_qty')` on lines: raises `ValidationError` if `actual_qty <= 0`.
- `@api.constrains('uom_id', 'yield_id')` on lines: raises `ValidationError` if the
  line's `uom_id` is in a different UoM category from the header's `input_uom_id`. This
  directly addresses DEC-017-U1 — a packaging-stage line in bottles (units category) while
  the input is in kg (weight category) is now rejected with a clear error message. Users
  may leave `uom_id` blank to bypass category validation while still recording the quantity.

**Deployment and rollback (DEC-017-V6):**
`famoil_yield_log` can be uninstalled from the Famoil DB without data loss to other modules:
1. If records must be preserved, dump them first: `SELECT * FROM famoil_batch_yield;`
2. Uninstall the module FIRST — via the Odoo UI (Settings → Apps → Batch Yield Log →
   Uninstall) or via CLI: `python odoo/odoo-bin -d Famoil -r odoo -u famoil_yield_log
   --stop-after-init` and then confirm removal via the Apps menu.
   This drops the DB tables and removes the module from `ir.module.module`.
3. Only after the DB uninstall completes: remove or rename the module directory
   `custom_addons/famoil_yield_log/`. Removing it before uninstall leaves the module
   registered in the DB as a broken reference.
4. All `famoil.batch.yield` and `famoil.batch.yield.line` records will be deleted by step 2.
5. Rollback to pre-install state: restore from `famoil_20261217_2005` (19MB, recorded in
   `backups/BACKUP_MANIFEST.md`) using `scripts/restore_famoil.sh`.

**Sponsor acceptance at merge (Aliyu Umaru, 2026-12-18):**
1. **E1 collateral items (DEC-017-V3) acknowledged and accepted:** `scripts/backup_famoil.sh`
   path fix (`/Users/mac/` → `${HOME}/`), `CLAUDE.md` addons-path correction, and
   `backups/BACKUP_MANIFEST.md` refresh are accepted as WP-MFG-01 collateral. Low-risk,
   non-functional corrections bundled for convenience.
2. **KNOWN-GAP-002 RESOLVED (2026-12-18):** TC-5 (pivot UAT) completed via programmatic
   JSON-RPC UAT against local Famoil DB. Window action confirmed (view_mode: pivot,tree);
   pivot view fields verified (batch_date, stage, product_id, yield_pct, actual_qty);
   read_group by stage and by batch_date × stage both return correct data. KNOWN-GAP-002
   marked RESOLVED in KNOWN_ISSUES.md. Post-merge UI test on Hetzner recommended.
3. **KNOWN-GAP-003 accepted for v1:** Reset-to-draft leaves no audit trail (no `mail.thread`
   tracking). Manager-only gate is in place. Audit trail deferred to WP-MFG-02.
4. **KNOWN-GAP-004 accepted for v1:** No `company_id` or `ir.rule` — single-company
   deployment only. Module must not be reused in a multi-company context until WP-MFG-03
   adds `company_id` and an `ir.rule`.

**Rule 5 note — test-only cr.execute (DEC-017-V7):**
`tests/test_famoil_yield_log.py:24` calls `env.cr.execute()` to set a default value on a
transient test column. This is test-only DDL that rolls back with the test transaction and
is never executed in production code. Per §8 Rule 5, raw SQL is permissible for read-only
diagnostic queries or cases where the ORM cannot perform the operation; this test-setup call
fits the latter (setting column defaults via `ALTER COLUMN` has no ORM equivalent). Documented
here per Rule 5's disclosure requirement.

**Revisit Conditions:**
- After 20+ batch records: review yield distribution, update BOM ratios if mean yield has drifted > 5% from current BOM prediction.
- When WP-MFG-02 (Option C wizard) is scoped: use yield log data to set wizard default estimates.
- If a second raw material (e.g., groundnut) is processed — extend `famoil_yield_log` to support multiple input product configurations.
- Multi-company template use: add `company_id` + `ir.rule` as a tracked migration (DEC-017-S1 revisit); schedule as WP-MFG-03 or multi-template expansion wave.

---

## DEC-018 — Governance Standards Uplift: Pre-Review Checker + AI-Agent Rules (WP-GOV-01)

**Decision:** Implement a static pre-review checker (`scripts/pre_review_check.py`) scoped to ERP-AGRO custom modules, add 10 AI-agent operating rules to `CLAUDE.md §8`, and publish `docs/ODOO17_BREAKING_CHANGES.md` as a reference catalogue.

**Date:** 2026-11-25

**Status:** IMPLEMENTED — `feat/gov-uplift-erp-agro`; 19/19 tests pass. G1 round-13: APPROVED_WITH_CONDITIONS (C-01 this commit; C-02 carry-forward to first ACL WP). G2 round-13: APPROVED_WITH_CONDITIONS (C1/C2 resolved df6cfba; C3 sponsor verification at merge). G3 round-13: APPROVED_WITH_CONDITIONS (C-G3-01 sponsor completes at merge; C-G3-02 carry-forward gate). `gov verify` → READY (2026-11-30). PR open; awaiting sponsor merge.

**Sponsor Acknowledgement:** _To be completed by sponsor at PR merge. Record the date and form of authorisation (e.g., "Authorized via session instruction YYYY-MM-DD" or "Approved at PR review YYYY-MM-DD")._

**Rationale:**

1. **Why a custom checker, not FERMA's?** FERMA's `pre_review_check.py` is scoped to `addons/ferma/ferma_road_maintenance` and includes FERMA-specific checks (action_* group guards, approval-log sudo pattern) that have no equivalent in ERP-AGRO's manufacturing/stock modules. ERP-AGRO's checker is scoped to `CUSTOM_MODULE_NAMES` (the three FamOil custom modules) and adds a hardcoded-ID guard (prevention for ISSUE-003 recurrence).

2. **Why branch-scoped XML check?** Scanning all XML on every pre-review would flag pre-existing violations in third-party om_* modules that we do not own and cannot fix without replacing them. The branch-scoped approach catches all XML files touched on the current branch (not limited to custom_addons/). The Odoo-specific patterns (portal_my_home_entry, t-field on `<t>`) would not appear in Docker Compose or GitHub Actions YAML/XML, so the broader scope is safe. Fallback to full custom-module scan only (via `_custom_module_dirs()`) when no git base is available.

3. **Why exclude `odoo/` and `venv/` from secrets scan?** The Odoo core test suite contains many legitimate test passwords (e.g., `password='Pl1bhD@2!kXZ'` in Odoo bus tests). Including these would generate ~30 false-positive secrets issues on every pre-review. Exclusion is correct: we do not modify `odoo/` (Rule 3) and the core is not ours to audit.

4. **Why a hardcoded-ID check?** ISSUE-003 (stock_crude_oil_tank_restriction used `CRUDE_OIL_TANK_IDS = {141, 142}`) was fixed manually in v17.0.1.1.0 but no automated gate existed to prevent recurrence. The pattern `^[A-Z_]+_ID[S]?\s*=\s*\{?\d` catches module-level constants of the form `SOME_ID = 141` or `TANK_IDS = {141, 142}`.

5. **Why 10 rules, not fewer?** The same 10-rule set was designed and validated for the FERMA pod (WP-GOV-01, DEC-21). Consistency across pods ensures cross-pod reviewers (G1–G3) can apply the same checklist. Rules 1–2 (native-first, OCA-first) replicate existing wording from `ARCHITECTURAL_PRINCIPLES.md` but are repeated here to make them actionable within the AI session context. Rule 10 reads "No live database changes without approval" rather than the broader "no production deployment" label used in FAMOIL_ROADMAP.md §12 summary: AI sessions in this repo do not perform code deploys or Odoo module upgrades (those are human-operator steps), but they could execute SQL or Odoo ORM mutations directly against the production DB; "live database changes" precisely describes the risk this rule guards against.

**Open Questions:**
- OQ-GOV-01: **RESOLVED (2026-11-25).** XML comment stripping added to `check_version_compat()` via `re.sub(r'<!--.*?-->', '', text, flags=re.DOTALL)` before the per-line loop. Test `test_commented_out_tfield_no_false_positive` confirms no false positive.
- OQ-GOV-02: §4–§6 of ODOO17_BREAKING_CHANGES.md (account.move renames, http.route signature, mail.thread signature) are manual-check only. Consider automated detection in a future pre_review_check.py extension.
- OQ-GOV-03: `check_inline_imports()` `in_method` state resets on any `def`/`class` boundary (indent heuristic). A nested `def` inside a method resets the flag prematurely. Accepted limitation for simple module code; revisit if false negatives appear in more complex nested structures.
- OQ-GOV-03b: `check_create_decorator()` uses `lines[max(0, i-3):i]` where `i` is the 1-indexed line number. This covers only 2 lines above `def create(` (0-indexed positions `i-3` and `i-2`). A decorator more than 2 lines above `def create(` (e.g., with an intervening long docstring or multiple decorators) is not found, causing a false negative. Accepted limitation; custom modules have simple decorator usage.
- OQ-GOV-04: **PARTIALLY RESOLVED 2026-12-18 (WP-MFG-01).** `check_acl_xml_ids()` now skips group refs whose module prefix is in `CROSS_MODULE_PREFIXES` (base, mail, mrp, stock, purchase, sale, account, hr, project, maintenance, analytic). This eliminates false positives for `mrp.group_mrp_user` and similar cross-module ACL refs. Remaining gap: a mistyped group name within a known prefix (e.g., `mrp.group_mrp_admins`) would pass silently. Full resolution requires cross-checking against the installed modules' own groups XML. See `scripts/pre_review_check.py:check_acl_xml_ids()`. Originally tracked as ISSUE-014 in KNOWN_ISSUES.md.
- OQ-GOV-05: `check_no_secrets()` SECRET_PATTERN covers `password` and `admin_passwd` only. It misses `api_key`, `token`, `private_key`, `secret`, `client_secret`, and similar. Address before any WP that adds external API integrations to `custom_addons/`. Note: `tests` directories are excluded from the scan by design — test fixture code intentionally contains detection patterns.
- OQ-GOV-06: After XML comment stripping in `check_version_compat()`, reported line numbers refer to the stripped text, not the original file. If a multi-line comment precedes the violation, the reported line may be off by N lines. Workaround: search the XML file for the pattern string to find the true line. Fix in a future pre_review_check.py extension by keeping a line-offset map during stripping.
- OQ-GOV-07: `TestCheckNoSecrets` does not test: (a) the `skip_dirs` exclusion of `odoo/` or `venv/` paths (regression guard for accidental removal of those entries), (b) the `admin_passwd` variant of SECRET_PATTERN, (c) `.xml`/`.conf`/`.env` file type coverage, or (d) the `'tests'` entry in `skip_dirs` which excludes both `scripts/tests/` and any `custom_addons/*/tests/` path component. Address before any WP that changes `check_no_secrets()`, `skip_dirs`, or adds a `tests/` directory to a custom module.
- OQ-GOV-08: The advisory WARNING `print()` path in `check_version_compat()` check 5c (`<tree>` deprecated) is not asserted in unit tests — tests only confirm it does not add to `ISSUES`. Capturing `stdout` in `TestCheckVersionCompatTreeTag` would add coverage but is deferred as low-value for a non-fatal advisory path. Accepted limitation.
- OQ-GOV-11: `check_create_decorator()` checks only 2 lines above `def create(` for a decorator. It accepts `@api.model` as a passing pattern (for the old Odoo 16 `@api.model def create(self, vals)` override style). In Odoo 17, `create()` overrides should use `@api.model_create_multi` with a recordset argument. If a future WP adds a `create()` override decorated with `@api.model` only, the checker will not flag it as a potential Odoo 16→17 porting issue. Address before any WP that adds a custom `create()` override to verify the correct decorator is used. OPEN.
- OQ-GOV-10: `check_no_secrets()` only scans files with `.py`, `.xml`, `.json`, `.conf`, `.cfg`, `.env` extensions. `.yml`/`.yaml` files (GitHub Actions workflows, Docker Compose, CI configs) and bare dotfiles without an extension (`.env` bare, `.htpasswd`, `.netrc`) are excluded. If a future WP adds inline credentials to a workflow file or bare dotfile, they will not be detected. Accepted for current scope; address before any WP that adds live credentials to workflow YAML or bare dotfiles.
- OQ-GOV-09: `HARDCODED_ID_PATTERN` (`^[A-Z_]+_ID[S]?\s*=\s*\{?\d`) has two detection gaps: (a) requires ALL-CAPS prefix — a mixed-case constant like `Crude_Oil_Tank_Id = 141` or `crude_oil_tank_id = 141` is not detected; (b) the `^` anchor with `re.MULTILINE` does not match lines with leading whitespace, so a class-level constant (`    TANK_IDS = {141}` inside a model class body) is also not detected. Accepted for current code base (all three custom modules define such constants at module scope with SCREAMING_SNAKE_CASE); revisit if new modules place ID constants inside a class body or use non-uppercase naming.

## DEC-019 — Docker extra-addons bind mount (fix/docker-extra-addons-bind-mount)

**Date:** 2026-12-20
**Status:** APPROVED — ops hotfix; E4 deviation explicitly accepted by sponsor 2026-12-21
**Work package:** N/A (deployment infrastructure fix, post WP-MFG-01 deploy)
**Sponsor acknowledgement:** Aliyu Umaru — instructed deploy 2026-12-20; accepted E4 deviation
(DEC-014 portability trade-off) 2026-12-21. DEC-014 amended accordingly.

### Problem

The base `odoo:17.0` Docker image declares `VOLUME ["/mnt/extra-addons"]`. Any `COPY` to that
path in a derived image is shadowed at runtime by an anonymous Docker volume created from the
prior container. Result: custom modules added after initial deployment (e.g. `famoil_yield_log`)
appear in `ir_module_module` (installed via `--stop-after-init` run with correct code) but the
Python class is absent at runtime → `KeyError: 'famoil.batch.yield'` on first page load.

### Decision

Replace the anonymous volume with an explicit bind mount in `docker/docker-compose.yml`:

```yaml
volumes:
  - ${CUSTOM_ADDONS_DIR:-../custom_addons}:/mnt/extra-addons:ro
  - odoo-data:/var/lib/odoo
```

`CUSTOM_ADDONS_DIR` is set in the host `.env` (e.g. `/opt/famoil/custom_addons` on Hetzner).
Omitting it falls back to `../custom_addons` relative to `docker/` — correct for local dev.
The `:ro` flag prevents the container from writing back to the host directory.

Deployment workflow: rsync module to host `CUSTOM_ADDONS_DIR`, confirm `o+rX` permissions,
install with `docker compose run --rm odoo odoo -d Famoil -i <module> --stop-after-init`,
then `docker compose restart odoo`. Full checklist: IMPLEMENTATION_HISTORY.md DEC-019 section.

**Rule 10 Deviation (2026-12-20):** The initial Hetzner module install (`-i famoil_yield_log`)
ran against the live DB on 2026-12-20 without a fresh backup (last backup 2026-12-18).
Recorded as a deviation in IMPLEMENTATION_HISTORY.md. Operator acknowledgement required at merge.

### Alternatives considered

- `docker cp` into the anonymous volume at deploy time — works but fragile; lost on volume prune
- Keeping anonymous volume + adding `-u` on every restart — unsafe for production
- **Copy addons to a non-declared-VOLUME path** (e.g. `/mnt/famoil-addons`) and update
  `addons_path` in `docker/odoo.conf` — this would have kept DEC-014's self-contained image
  with no E4 deviation and no ISSUE-015. Rejected in favour of the bind-mount because (a) the
  `/opt/famoil/custom_addons/` rsync target was already in place, (b) a rebuild-per-deploy cycle
  was considered heavier for the current deploy cadence, and (c) the sponsor accepted the E4
  deviation (2026-12-21). A follow-up work item (SPEC-MFG-xx or DEC-020) may revisit this to
  close ISSUE-015 and restore DEC-014 portability.
- **`docker compose build` + `up -d --renew-anon-volumes`** — rebuilds the image with the latest
  `custom_addons/` COPY layer, then recreates the container forcing Docker to create a fresh
  anonymous volume from the new image layer. This would have preserved the DEC-014 self-contained
  image with no bind-mount dependency, no E4 deviation, and no ISSUE-015. Rejected because (a)
  `custom_addons/` evolves faster than OCA addons, making rebuild-per-module-change costly, and
  (b) the rsync-to-host pattern was already operational. This option is noted here for the sponsor:
  it is a viable recovery path to restore DEC-014 portability and close ISSUE-015 in a future DEC.

### Impact

- `docker/docker-compose.yml` — odoo volumes section only
- No code change; no DB change; no Odoo module version bump
- Server `/opt/famoil/custom_addons/` is already the rsync target (unchanged)

### Portability trade-off (E4 Architecture Deviation — acknowledged)

DEC-014 delivered a self-contained portable Docker image. This change makes the compose file
depend on `CUSTOM_ADDONS_DIR` being set (or the `../custom_addons` default existing). The
Dockerfile `COPY custom_addons/ /mnt/extra-addons/` remains and covers the image layer, but it
is shadowed by the bind mount in compose deployments. CI `docker-build.yml` does a build-only
dry-run and does not run the container, so CI is unaffected. Local `docker compose up` without
`CUSTOM_ADDONS_DIR` uses `../custom_addons` (the default), which resolves to the repo's
`custom_addons/` — same as the COPY, so local dev is equivalent.

### File ownership

The Dockerfile `chown -R odoo:odoo /mnt/extra-addons` applies to the image layer only; a bind
mount uses the host's ownership. On Hetzner, files are owned by `root` after rsync. The
container's `odoo` user (uid 101) needs read access. The `:ro` flag prevents any write-back.
If Odoo fails to read a module, run `chmod -R o+rX /opt/famoil/custom_addons/` on the host.

### Rollback

Take a DB backup first (Rule 10), then revert the bind-mount line in `docker-compose.yml`
and run:
```bash
docker compose -f docker/docker-compose.yml --env-file docker/.env up -d \
  --force-recreate --renew-anon-volumes --no-deps odoo
```
Note: when the mount spec changes, Docker creates a NEW anonymous volume filled from the
image layer (Dockerfile COPY). The old anonymous volume is NOT reused. Any rsync-only modules
not baked into the image will be absent — recover with `docker cp` or rebuild. See
IMPLEMENTATION_HISTORY.md DEC-019 for the full pre-deploy checklist.

### Known gaps

- File ownership on host must be o+rX for the odoo user to read (see above). Not enforced by scripts.
