from odoo.tests.common import TransactionCase
from odoo.exceptions import AccessError, UserError, ValidationError


class TestFamOilYieldLog(TransactionCase):
    """
    Unit tests for famoil_yield_log module.
    All fixtures are created in-test using stable XML IDs and create() — no
    dependency on named FamOil DB products. Tests run on any clean Odoo 17 DB.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))

        # Stable UoM reference — works on any Odoo 17 install
        cls.kg = cls.env.ref('uom.product_uom_kgm')

        # Some Odoo instances have required columns on product_template
        # (e.g. sale_line_warn, purchase_line_warn) with NOT NULL but no SQL
        # DEFAULT. Set transient SQL defaults so test products can be created.
        # PostgreSQL DDL is transactional; this is rolled back with the class.
        cls.env.cr.execute("""
            DO $$ BEGIN
                IF EXISTS (SELECT 1 FROM information_schema.columns
                           WHERE table_name='product_template'
                             AND column_name='sale_line_warn'
                             AND is_nullable='NO'
                             AND column_default IS NULL)
                THEN ALTER TABLE product_template
                     ALTER COLUMN sale_line_warn SET DEFAULT 'no-message'; END IF;
                IF EXISTS (SELECT 1 FROM information_schema.columns
                           WHERE table_name='product_template'
                             AND column_name='purchase_line_warn'
                             AND is_nullable='NO'
                             AND column_default IS NULL)
                THEN ALTER TABLE product_template
                     ALTER COLUMN purchase_line_warn SET DEFAULT 'no-message'; END IF;
            END $$
        """)

        # Create minimal test products (not dependent on FamOil DB data).
        # SQL defaults patched above ensure required columns like sale_line_warn
        # do not violate NOT NULL when the ORM's Python default isn't applied.
        Product = cls.env['product.product']

        def make_product(name, ptype='product'):
            return Product.create({'name': name, 'type': ptype,
                                   'uom_id': cls.kg.id, 'uom_po_id': cls.kg.id})

        cls.p_input = make_product('Test SoyaBean')
        cls.p_oil   = make_product('Test Crude Oil')
        cls.p_cake  = make_product('Test Soya Cake')
        cls.p_waste = make_product('Test Production Waste', ptype='consu')

        # Group references
        cls.mrp_manager_group = cls.env.ref('mrp.group_mrp_manager')
        cls.mrp_user_group = cls.env.ref('mrp.group_mrp_user')

        # Test users
        cls.mrp_user = cls.env['res.users'].create({
            'name': 'Test MRP User',
            'login': 'test_mrp_user_yield@test.local',
            'groups_id': [(6, 0, [cls.mrp_user_group.id])],
        })
        cls.mrp_manager = cls.env['res.users'].create({
            'name': 'Test MRP Manager',
            'login': 'test_mrp_manager_yield@test.local',
            'groups_id': [(6, 0, [cls.mrp_manager_group.id])],
        })

    def _make_batch(self, input_qty=1000.0, lines=None):
        vals = {
            'batch_date': '2026-12-17',
            'stage': 'extraction',
            'input_product_id': self.p_input.id,
            'input_qty': input_qty,
            'input_uom_id': self.kg.id,
        }
        if lines:
            vals['line_ids'] = [
                (0, 0, {'product_id': p.id, 'actual_qty': qty, 'uom_id': self.kg.id})
                for p, qty in lines
            ]
        return self.env['famoil.batch.yield'].create(vals)

    # ── TC-2: yield % computation ─────────────────────────────────────────

    def test_yield_pct_computation(self):
        batch = self._make_batch(lines=[
            (self.p_oil, 138.5),
            (self.p_cake, 843.0),
            (self.p_waste, 11.0),
        ])
        oil_line = batch.line_ids.filtered(lambda l: l.product_id == self.p_oil)
        self.assertAlmostEqual(oil_line.yield_pct, 13.85, places=2,
                               msg="Oil yield % should be 138.5/1000*100 = 13.85")
        cake_line = batch.line_ids.filtered(lambda l: l.product_id == self.p_cake)
        self.assertAlmostEqual(cake_line.yield_pct, 84.30, places=2,
                               msg="Cake yield % should be 843/1000*100 = 84.30")

    # ── TC-3: mass balance warning ────────────────────────────────────────

    def test_mass_balance_warning_fires_above_102pct(self):
        batch = self._make_batch(lines=[(self.p_oil, 1030.0)])
        self.assertTrue(batch.mass_balance_warning,
                        "Warning should fire when output > 102% of input")

    def test_mass_balance_no_warning_within_limit(self):
        batch = self._make_batch(lines=[(self.p_oil, 1019.0)])
        self.assertFalse(batch.mass_balance_warning,
                         "No warning when output <= 102% of input")

    # ── TC-4: MO link is optional ─────────────────────────────────────────

    def test_mo_link_optional_saves_without_mo(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        self.assertFalse(batch.mo_id, "Yield record must save without an MO link")

    # ── TC-6: confirmed record is read-only server-side ───────────────────

    def test_confirmed_header_is_readonly(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        self.assertEqual(batch.state, 'confirmed')
        with self.assertRaises(UserError,
                               msg="Write to confirmed header must raise UserError"):
            batch.write({'notes': 'attempt to modify confirmed record'})

    def test_confirmed_line_write_blocked(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        line = batch.line_ids[0]
        with self.assertRaises(UserError,
                               msg="Write to line of confirmed batch must raise UserError"):
            line.write({'actual_qty': 999.0})

    def test_confirmed_line_create_blocked(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        with self.assertRaises(UserError,
                               msg="Create line on confirmed batch must raise UserError"):
            self.env['famoil.batch.yield.line'].create({
                'yield_id': batch.id,
                'product_id': self.p_cake.id,
                'actual_qty': 50.0,
                'uom_id': self.kg.id,
            })

    def test_confirmed_line_unlink_blocked(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        line = batch.line_ids[0]
        with self.assertRaises(UserError,
                               msg="Delete line of confirmed batch must raise UserError"):
            line.unlink()

    def test_confirmed_header_allows_state_to_draft_for_manager(self):
        # Manager write({'state': 'draft'}) must pass through the write() guard
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        batch.with_user(self.mrp_manager).write({'state': 'draft'})
        self.assertEqual(batch.state, 'draft')

    def test_mrp_user_cannot_reset_draft_via_orm(self):
        # Direct ORM write({'state': 'draft'}) by an MRP User must be blocked
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        with self.assertRaises(UserError,
                               msg="MRP user direct ORM state→draft must raise UserError"):
            batch.with_user(self.mrp_user).write({'state': 'draft'})

    def test_confirmed_header_unlink_blocked(self):
        # Even a manager cannot delete a confirmed record without resetting to draft first
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        with self.assertRaises(UserError,
                               msg="Unlink on confirmed header must raise UserError"):
            batch.with_user(self.mrp_manager).unlink()

    # ── TC-7: draft record is editable ───────────────────────────────────

    def test_draft_header_is_editable(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.write({'notes': 'edit on draft'})
        self.assertEqual(batch.notes, 'edit on draft')

    def test_draft_lines_add_remove(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        # Add a line
        batch.write({'line_ids': [(0, 0, {
            'product_id': self.p_cake.id,
            'actual_qty': 843.0,
            'uom_id': self.kg.id,
        })]})
        self.assertEqual(len(batch.line_ids), 2, "Should have 2 lines after add")
        # Remove a line
        line_to_remove = batch.line_ids[0]
        batch.write({'line_ids': [(2, line_to_remove.id)]})
        self.assertEqual(len(batch.line_ids), 1, "Should have 1 line after remove")

    # ── Access control: only managers may reset to draft ─────────────────

    def test_reset_draft_blocked_for_mrp_user(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        with self.assertRaises(UserError,
                               msg="MRP user must not reset confirmed record to draft"):
            batch.with_user(self.mrp_user).action_reset_draft()

    def test_reset_draft_allowed_for_mrp_manager(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        batch.with_user(self.mrp_manager).action_reset_draft()
        self.assertEqual(batch.state, 'draft',
                         "Manufacturing manager must be able to reset confirmed record to draft")

    # ── Confirm empty lines raises UserError ─────────────────────────────

    def test_confirm_empty_lines_raises(self):
        batch = self._make_batch()
        with self.assertRaises(UserError):
            batch.action_confirm()

    # ── Direct ORM confirm blocked without lines ──────────────────────────

    def test_direct_orm_confirm_without_lines_blocked(self):
        batch = self._make_batch()
        with self.assertRaises(UserError,
                               msg="Direct ORM write({'state':'confirmed'}) without lines must raise UserError"):
            batch.write({'state': 'confirmed'})

    def test_direct_orm_confirm_with_lines_succeeds(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.write({'state': 'confirmed'})
        self.assertEqual(batch.state, 'confirmed')

    # ── Line re-parenting into confirmed parent blocked ───────────────────

    def test_line_reparent_into_confirmed_blocked(self):
        confirmed_batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        confirmed_batch.action_confirm()
        draft_batch = self._make_batch(lines=[(self.p_cake, 843.0)])
        line = draft_batch.line_ids[0]
        with self.assertRaises(UserError,
                               msg="Re-parenting a line into a confirmed batch must raise UserError"):
            line.write({'yield_id': confirmed_batch.id})

    def test_line_reparent_out_of_confirmed_blocked(self):
        confirmed_batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        confirmed_batch.action_confirm()
        draft_batch = self._make_batch(lines=[(self.p_cake, 843.0)])
        line = confirmed_batch.line_ids[0]
        with self.assertRaises(UserError,
                               msg="Re-parenting a line out of a confirmed batch must raise UserError"):
            line.write({'yield_id': draft_batch.id})

    def test_create_with_confirmed_state_forced_to_draft(self):
        # create() must force state=draft even if caller passes state='confirmed'
        batch = self.env['famoil.batch.yield'].create({
            'batch_date': '2026-12-18',
            'stage': 'extraction',
            'input_product_id': self.p_input.id,
            'input_qty': 100.0,
            'input_uom_id': self.kg.id,
            'state': 'confirmed',
        })
        self.assertEqual(batch.state, 'draft',
                         "create() must force state=draft regardless of passed value")

    # ── Non-MRP user cannot access yield records (ACL) ───────────────────

    def test_non_mrp_user_cannot_create_yield_record(self):
        plain_user = self.env['res.users'].create({
            'name': 'Test Plain User',
            'login': 'test_plain_user_yield@test.local',
            'groups_id': [(6, 0, [])],
        })
        with self.assertRaises(AccessError,
                               msg="User with no MRP group must not create yield records"):
            self.env['famoil.batch.yield'].with_user(plain_user).create({
                'batch_date': '2026-12-18',
                'stage': 'extraction',
                'input_product_id': self.p_input.id,
                'input_qty': 100.0,
                'input_uom_id': self.kg.id,
            })

    def test_non_mrp_user_cannot_read_yield_record(self):
        batch = self._make_batch(lines=[(self.p_oil, 100.0)])
        plain_user = self.env['res.users'].create({
            'name': 'Test Plain Read User',
            'login': 'test_plain_read_yield@test.local',
            'groups_id': [(6, 0, [])],
        })
        with self.assertRaises(AccessError,
                               msg="User with no MRP group must not read yield records"):
            self.env['famoil.batch.yield'].with_user(plain_user).search([('id', '=', batch.id)])

    def test_non_mrp_user_cannot_write_yield_record(self):
        batch = self._make_batch(lines=[(self.p_oil, 100.0)])
        plain_user = self.env['res.users'].create({
            'name': 'Test Plain Write User',
            'login': 'test_plain_write_yield@test.local',
            'groups_id': [(6, 0, [])],
        })
        with self.assertRaises(AccessError,
                               msg="User with no MRP group must not write yield records"):
            batch.with_user(plain_user).write({'notes': 'hack'})

    def test_mrp_manager_cannot_edit_confirmed_record(self):
        batch = self._make_batch(lines=[(self.p_oil, 100.0)])
        batch.action_confirm()
        with self.assertRaises(UserError,
                               msg="MRP Manager must not edit a confirmed yield record"):
            batch.with_user(self.mrp_manager).write({'notes': 'manager edit attempt'})

    # ── MRP User can create and confirm ──────────────────────────────────

    def test_mrp_user_can_create_batch(self):
        try:
            batch = self.env['famoil.batch.yield'].with_user(self.mrp_user).create({
                'batch_date': '2026-12-18',
                'stage': 'extraction',
                'input_product_id': self.p_input.id,
                'input_qty': 200.0,
                'input_uom_id': self.kg.id,
            })
            self.assertTrue(batch.id, "MRP User must be able to create a yield record")
        except AccessError:
            self.fail("MRP User must be able to create a yield record")

    # ── ACL: MRP User cannot delete yield records (perm_unlink=0) ────────

    def test_mrp_user_cannot_delete_header(self):
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        with self.assertRaises(AccessError,
                               msg="MRP user must not be able to unlink a yield record"):
            batch.with_user(self.mrp_user).unlink()

    # ── Quantity and UoM constraints ─────────────────────────────────────────

    def test_nonpositive_input_qty_blocked(self):
        with self.assertRaises(ValidationError,
                               msg="Input qty=0 must raise ValidationError"):
            self.env['famoil.batch.yield'].create({
                'batch_date': '2026-12-18',
                'stage': 'extraction',
                'input_product_id': self.p_input.id,
                'input_qty': 0.0,
                'input_uom_id': self.kg.id,
            })

    def test_nonpositive_output_qty_blocked(self):
        batch = self._make_batch()
        with self.assertRaises(ValidationError,
                               msg="actual_qty=0 must raise ValidationError"):
            self.env['famoil.batch.yield.line'].create({
                'yield_id': batch.id,
                'product_id': self.p_oil.id,
                'actual_qty': 0.0,
                'uom_id': self.kg.id,
            })

    def test_uom_category_mismatch_blocked(self):
        # Units of measure: 'unit(s)' category vs 'Weight' category
        unit_uom = self.env.ref('uom.product_uom_unit', raise_if_not_found=False)
        if not unit_uom:
            self.skipTest("uom.product_uom_unit not available")
        batch = self._make_batch()
        with self.assertRaises(ValidationError,
                               msg="Mixing weight and unit UoM categories must raise ValidationError"):
            self.env['famoil.batch.yield.line'].create({
                'yield_id': batch.id,
                'product_id': self.p_oil.id,
                'actual_qty': 10.0,
                'uom_id': unit_uom.id,
            })

    def test_uom_same_category_allowed_and_yield_converted(self):
        gram_uom = self.env.ref('uom.product_uom_gram', raise_if_not_found=False)
        if not gram_uom:
            self.skipTest("uom.product_uom_gram not available")
        # 1000 kg input, 140000 g oil output — should yield 14.0% after UoM conversion
        batch = self._make_batch(input_qty=1000.0)
        line = self.env['famoil.batch.yield.line'].create({
            'yield_id': batch.id,
            'product_id': self.p_oil.id,
            'actual_qty': 140000.0,
            'uom_id': gram_uom.id,
        })
        self.assertTrue(line.id, "Same-category UoM (grams vs kg) must be allowed")
        self.assertAlmostEqual(line.yield_pct, 14.0, places=1,
                               msg="140000g / 1000kg = 14%% after UoM conversion")

    def test_mixed_uom_header_totals_and_warning(self):
        """Header totals convert g→kg; mass_balance_warning fires above 102%."""
        gram_uom = self.env.ref('uom.product_uom_gram', raise_if_not_found=False)
        if not gram_uom:
            self.skipTest("uom.product_uom_gram not available")
        # 1000 kg input; two output lines: 140 kg + 820000 g = 140 + 820 = 960 kg total < 1020 kg
        batch = self._make_batch(input_qty=1000.0)
        self.env['famoil.batch.yield.line'].create([
            {'yield_id': batch.id, 'product_id': self.p_oil.id,
             'actual_qty': 140.0, 'uom_id': self.kg.id},
            {'yield_id': batch.id, 'product_id': self.p_cake.id,
             'actual_qty': 820000.0, 'uom_id': gram_uom.id},
        ])
        self.assertAlmostEqual(batch.total_output_qty, 960.0, places=1,
                               msg="140kg + 820000g should total 960kg after conversion")
        self.assertFalse(batch.mass_balance_warning,
                         msg="960kg / 1000kg = 96%% — no warning expected")
        # Now push over 102%: 1050 kg line
        line_over = self.env['famoil.batch.yield.line'].create({
            'yield_id': batch.id, 'product_id': self.p_oil.id,
            'actual_qty': 90000.0, 'uom_id': gram_uom.id,
        })
        self.assertGreater(batch.total_output_qty, batch.input_qty * 1.02,
                           msg="Total > 102%% input should trigger warning")
        self.assertTrue(batch.mass_balance_warning,
                        msg="mass_balance_warning should be True above 102%%")

    def test_header_uom_change_revalidates_lines(self):
        unit_uom = self.env.ref('uom.product_uom_unit', raise_if_not_found=False)
        if not unit_uom:
            self.skipTest("uom.product_uom_unit not available")
        # Create a batch with kg input and a kg output line
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        # Switching input UoM to 'unit' category should fail because line uses kg (weight)
        with self.assertRaises(ValidationError,
                               msg="Changing header input_uom_id to incompatible category "
                                   "when lines exist must raise ValidationError"):
            batch.write({'input_uom_id': unit_uom.id})

    def test_confirm_with_simultaneous_line_removal_blocked(self):
        """write({'state':'confirmed','line_ids':[(5,0,0)]}) must not leave confirmed+empty."""
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        with self.assertRaises(UserError,
                               msg="Simultaneous confirm+line-removal must raise UserError"):
            # ORM command 5 = unlink all one2many children
            batch.write({'state': 'confirmed', 'line_ids': [(5, 0, 0)]})
        # batch must remain draft with its line intact
        self.assertEqual(batch.state, 'draft')

    def test_confirmed_header_mrp_user_rejects_field_edit(self):
        """MRP User gets UserError when editing non-state fields on a confirmed header."""
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        with self.assertRaises(UserError,
                               msg="Confirmed header must reject non-state field edit from MRP user"):
            batch.with_user(self.mrp_user).write({'notes': 'attempt by mrp user'})

    def test_mrp_user_can_delete_draft_line(self):
        """MRP User may delete an output line from a draft record."""
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        line = batch.line_ids[0]
        # Should not raise — ACL grants unlink; ORM guard only blocks confirmed
        batch.with_user(self.mrp_user)
        line.with_user(self.mrp_user).unlink()
        self.assertFalse(batch.line_ids, "Draft line should be deleted by MRP user")

    def test_mrp_user_cannot_delete_confirmed_line(self):
        """MRP User gets UserError when deleting a line from a confirmed record."""
        batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        batch.action_confirm()
        line = batch.line_ids[0]
        with self.assertRaises(UserError,
                               msg="Deleting a line of a confirmed record must raise UserError"):
            line.with_user(self.mrp_user).unlink()

    def test_mrp_user_can_confirm_draft_record(self):
        """MRP User (not just manager) must be able to confirm a draft record."""
        batch = self.env['famoil.batch.yield'].with_user(self.mrp_user).create({
            'batch_date': '2026-12-18',
            'stage': 'extraction',
            'input_product_id': self.p_input.id,
            'input_qty': 500.0,
            'input_uom_id': self.kg.id,
        })
        self.env['famoil.batch.yield.line'].with_user(self.mrp_user).create({
            'yield_id': batch.id,
            'product_id': self.p_oil.id,
            'actual_qty': 70.0,
            'uom_id': self.kg.id,
        })
        batch.with_user(self.mrp_user).action_confirm()
        self.assertEqual(batch.state, 'confirmed',
                         "MRP User must be able to confirm a draft yield record")

    def test_mrp_user_can_add_lines_to_draft(self):
        """MRP User must be able to create and modify output lines on a draft record."""
        batch = self._make_batch()
        line = self.env['famoil.batch.yield.line'].with_user(self.mrp_user).create({
            'yield_id': batch.id,
            'product_id': self.p_oil.id,
            'actual_qty': 100.0,
            'uom_id': self.kg.id,
        })
        self.assertTrue(line.id, "MRP User must be able to create a line on a draft record")
        line.with_user(self.mrp_user).write({'actual_qty': 110.0})
        self.assertAlmostEqual(line.actual_qty, 110.0,
                               msg="MRP User must be able to update a draft line")

    def test_mixed_state_write_raises_for_confirmed_records(self):
        """write() on a recordset mixing confirmed + draft must block for confirmed entries."""
        draft_batch = self._make_batch()
        confirmed_batch = self._make_batch(lines=[(self.p_oil, 140.0)])
        confirmed_batch.action_confirm()
        mixed = draft_batch | confirmed_batch
        with self.assertRaises(UserError,
                               msg="write() on a mixed confirmed/draft set must raise"):
            mixed.write({'notes': 'attempt'})

    def test_tc1_three_lines_confirm_then_locked(self):
        """TC-1 (smoke equivalent): 3 output lines, confirm, then verify full lock."""
        batch = self._make_batch(lines=[
            (self.p_oil,   140.0),
            (self.p_cake,  843.0),
            (self.p_waste,  17.0),
        ])
        self.assertEqual(len(batch.line_ids), 3)
        batch.action_confirm()
        self.assertEqual(batch.state, 'confirmed')
        # Header write blocked
        with self.assertRaises(UserError,
                               msg="Confirmed header must reject arbitrary writes"):
            batch.write({'notes': 'tamper'})
        # Line write blocked
        with self.assertRaises(UserError,
                               msg="Confirmed line write must be blocked"):
            batch.line_ids[0].write({'actual_qty': 999.0})
        # Line create blocked
        with self.assertRaises(UserError,
                               msg="Adding a line to a confirmed batch must be blocked"):
            self.env['famoil.batch.yield.line'].create({
                'yield_id': batch.id,
                'product_id': self.p_waste.id,
                'actual_qty': 5.0,
                'uom_id': self.kg.id,
            })
        # Unlink blocked
        with self.assertRaises(UserError,
                               msg="Deleting a confirmed batch header must be blocked"):
            batch.unlink()
