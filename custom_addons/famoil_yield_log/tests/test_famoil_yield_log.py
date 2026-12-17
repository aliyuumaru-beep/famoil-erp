from odoo.tests.common import TransactionCase
from odoo.exceptions import UserError


class TestFamOilYieldLog(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        Product = cls.env['product.product']
        Uom = cls.env['uom.uom']

        cls.kg = Uom.search([('name', '=', 'kg')], limit=1)
        cls.soyabean = Product.search([('name', 'ilike', 'SoyaBean')], limit=1)
        cls.crude_oil = Product.search(
            [('name', 'ilike', 'Crude Soya Oil'), ('type', '=', 'product')], limit=1
        )
        cls.soya_cake = Product.search([('name', 'ilike', 'Soya Cake')], limit=1)
        cls.waste = Product.search([('name', 'ilike', 'Production Waste')], limit=1)

        # Manufacturing Manager group for reset_draft tests
        cls.mrp_manager_group = cls.env.ref('mrp.group_mrp_manager')
        cls.mrp_user_group = cls.env.ref('mrp.group_mrp_user')

    def _make_batch(self, input_qty=1000.0, lines=None):
        vals = {
            'batch_date': '2026-12-17',
            'stage': 'extraction',
            'input_product_id': self.soyabean.id,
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
            (self.crude_oil, 138.5),
            (self.soya_cake, 843.0),
            (self.waste, 11.0),
        ])
        oil_line = batch.line_ids.filtered(lambda l: l.product_id == self.crude_oil)
        self.assertAlmostEqual(oil_line.yield_pct, 13.85, places=2,
                               msg="Oil yield % should be 138.5/1000*100 = 13.85")
        cake_line = batch.line_ids.filtered(lambda l: l.product_id == self.soya_cake)
        self.assertAlmostEqual(cake_line.yield_pct, 84.30, places=2,
                               msg="Cake yield % should be 843/1000*100 = 84.30")

    # ── TC-3: mass balance warning ────────────────────────────────────────

    def test_mass_balance_warning_fires_above_102pct(self):
        batch = self._make_batch(lines=[(self.crude_oil, 1030.0)])
        self.assertTrue(batch.mass_balance_warning,
                        "Warning should fire when output > 102% of input")

    def test_mass_balance_no_warning_within_limit(self):
        batch = self._make_batch(lines=[(self.crude_oil, 1019.0)])
        self.assertFalse(batch.mass_balance_warning,
                         "No warning when output <= 102% of input")

    # ── TC-6: confirmed record is read-only server-side ───────────────────

    def test_confirmed_record_is_readonly(self):
        batch = self._make_batch(lines=[(self.crude_oil, 140.0)])
        batch.action_confirm()
        self.assertEqual(batch.state, 'confirmed')
        with self.assertRaises(UserError, msg="Write to confirmed record must raise UserError"):
            batch.write({'notes': 'attempt to modify confirmed record'})

    def test_confirmed_record_allows_state_to_draft(self):
        # The write() override must not block the state→draft transition itself
        batch = self._make_batch(lines=[(self.crude_oil, 140.0)])
        batch.action_confirm()
        # Directly writing state='draft' should succeed (action_reset_draft path)
        batch.write({'state': 'draft'})
        self.assertEqual(batch.state, 'draft')

    # ── TC-7: draft record is editable ───────────────────────────────────

    def test_draft_record_is_editable(self):
        batch = self._make_batch(lines=[(self.crude_oil, 140.0)])
        self.assertEqual(batch.state, 'draft')
        batch.write({'notes': 'edit on draft — should succeed'})
        self.assertEqual(batch.notes, 'edit on draft — should succeed')

    # ── Access control: only managers may reset to draft ─────────────────

    def test_reset_draft_blocked_for_mrp_user(self):
        # Create a user with only MRP user role (not manager)
        mrp_user = self.env['res.users'].create({
            'name': 'Test MRP User',
            'login': 'test_mrp_user_yield@famoil.test',
            'groups_id': [(6, 0, [self.mrp_user_group.id])],
        })
        batch = self._make_batch(lines=[(self.crude_oil, 140.0)])
        batch.action_confirm()
        with self.assertRaises(UserError,
                               msg="MRP user must not be able to reset confirmed record to draft"):
            batch.with_user(mrp_user).action_reset_draft()

    def test_reset_draft_allowed_for_mrp_manager(self):
        mrp_manager = self.env['res.users'].create({
            'name': 'Test MRP Manager',
            'login': 'test_mrp_manager_yield@famoil.test',
            'groups_id': [(6, 0, [self.mrp_manager_group.id])],
        })
        batch = self._make_batch(lines=[(self.crude_oil, 140.0)])
        batch.action_confirm()
        batch.with_user(mrp_manager).action_reset_draft()
        self.assertEqual(batch.state, 'draft',
                         "Manufacturing manager must be able to reset confirmed record to draft")

    # ── Confirm empty lines raises UserError ─────────────────────────────

    def test_confirm_empty_lines_raises(self):
        batch = self._make_batch()  # no lines
        with self.assertRaises(UserError):
            batch.action_confirm()
