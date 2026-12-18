from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class FamOilBatchYield(models.Model):
    _name = 'famoil.batch.yield'
    _description = 'Batch Yield Record'
    _order = 'batch_date desc, id desc'
    _rec_name = 'name'

    name = fields.Char(string='Reference', readonly=True, default='New', copy=False)
    batch_date = fields.Date(string='Batch Date', required=True, default=fields.Date.today)
    stage = fields.Selection([
        ('extraction', 'Extraction'),
        ('refining', 'Refining'),
        ('packaging', 'Packaging'),
    ], string='Stage', required=True)
    input_product_id = fields.Many2one(
        'product.product', string='Input Product', required=True,
        domain=[('type', 'in', ['product', 'consu'])],
    )
    input_qty = fields.Float(string='Input Quantity', required=True, digits=(16, 3))
    input_uom_id = fields.Many2one('uom.uom', string='Unit of Measure', required=True)
    mo_id = fields.Many2one(
        'mrp.production', string='Manufacturing Order',
        domain=[('state', 'not in', ['draft', 'cancel'])],
    )
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
    ], string='Status', default='draft', required=True, index=True)
    notes = fields.Text(string='Notes')
    line_ids = fields.One2many('famoil.batch.yield.line', 'yield_id', string='Output Lines')

    total_output_qty = fields.Float(
        string='Total Output Qty', compute='_compute_totals', store=True, digits=(16, 3),
    )
    mass_balance_warning = fields.Boolean(
        string='Mass Balance Warning', compute='_compute_totals', store=True,
    )

    @api.depends('line_ids.actual_qty', 'line_ids.uom_id', 'input_qty', 'input_uom_id')
    def _compute_totals(self):
        for rec in self:
            if rec.input_uom_id:
                total = sum(
                    (line.uom_id._compute_quantity(line.actual_qty, rec.input_uom_id)
                     if line.uom_id
                        and line.uom_id.category_id == rec.input_uom_id.category_id
                     else line.actual_qty)
                    for line in rec.line_ids
                )
            else:
                total = sum(rec.line_ids.mapped('actual_qty'))
            rec.total_output_qty = total
            rec.mass_balance_warning = bool(
                rec.input_qty > 0 and total > rec.input_qty * 1.02
            )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('famoil.batch.yield') or 'New'
                )
            # Records always start as draft; confirmed state requires going through
            # action_confirm() which enforces the output-lines check.
            vals['state'] = 'draft'
        return super().create(vals_list)

    @api.constrains('input_qty')
    def _check_positive_input_qty(self):
        for rec in self:
            if rec.input_qty <= 0:
                raise ValidationError(_("Input quantity must be greater than zero."))

    @api.constrains('input_uom_id')
    def _check_lines_uom_category(self):
        for rec in self:
            if not rec.input_uom_id:
                continue
            for line in rec.line_ids:
                if line.uom_id and line.uom_id.category_id != rec.input_uom_id.category_id:
                    raise ValidationError(_(
                        "Cannot change input UoM: output line '%(product)s' uses "
                        "'%(out_uom)s' (%(out_cat)s), which is incompatible with "
                        "the new input UoM '%(in_uom)s' (%(in_cat)s).",
                        product=line.product_id.name,
                        out_uom=line.uom_id.name,
                        out_cat=line.uom_id.category_id.name,
                        in_uom=rec.input_uom_id.name,
                        in_cat=rec.input_uom_id.category_id.name,
                    ))

    def _check_lines_before_confirm(self):
        for rec in self:
            if not rec.line_ids:
                raise UserError(_("Cannot confirm: no output lines recorded."))

    def write(self, vals):
        confirmed = self.filtered(lambda r: r.state == 'confirmed')
        if confirmed:
            only_state_to_draft = set(vals.keys()) == {'state'} and vals.get('state') == 'draft'
            if not only_state_to_draft:
                raise UserError(_(
                    "Confirmed yield records are read-only. "
                    "Reset to draft before making changes."
                ))
            # Manager check enforced at ORM level so XMLRPC/direct-ORM callers
            # also respect the gate (not only action_reset_draft UI method).
            if not self.env.user.has_group('mrp.group_mrp_manager'):
                raise UserError(_(
                    "Only a Manufacturing Manager can reset a confirmed yield record to draft."
                ))
        result = super().write(vals)
        # Post-write check: a simultaneous {'state': 'confirmed', 'line_ids': [(5,)]}
        # would pass a pre-write lines check, then remove all lines inside super().
        # Checking after super() catches that edge case.
        if vals.get('state') == 'confirmed':
            self.filtered(lambda r: r.state == 'confirmed')._check_lines_before_confirm()
        return result

    def unlink(self):
        for rec in self:
            if rec.state == 'confirmed':
                raise UserError(_(
                    "Cannot delete a confirmed yield record. Reset to draft first."
                ))
        return super().unlink()

    @api.onchange('input_product_id')
    def _onchange_input_product(self):
        if self.input_product_id:
            self.input_uom_id = self.input_product_id.uom_id

    @api.onchange('stage')
    def _onchange_stage_uom_caution(self):
        if self.stage == 'packaging':
            return {'warning': {
                'title': _('UoM Caution — Packaging Stage'),
                'message': _(
                    "The Packaging stage typically converts kg of oil into "
                    "bottled units (e.g. 25L, 5L). Yield % and mass balance "
                    "will reflect output units per kg input, not a true mass "
                    "yield. Interpret these figures accordingly (DEC-017-U1)."
                ),
            }}

    def action_confirm(self):
        self._check_lines_before_confirm()
        for rec in self:
            rec.state = 'confirmed'

    def action_reset_draft(self):
        # Defence-in-depth: UI-level check; ORM-level check is in write().
        if not self.env.user.has_group('mrp.group_mrp_manager'):
            raise UserError(_(
                "Only a Manufacturing Manager can reset a confirmed yield record to draft."
            ))
        for rec in self:
            rec.state = 'draft'


class FamOilBatchYieldLine(models.Model):
    _name = 'famoil.batch.yield.line'
    _description = 'Batch Yield Output Line'
    _order = 'yield_id, id'

    yield_id = fields.Many2one(
        'famoil.batch.yield', string='Yield Record',
        required=True, ondelete='cascade', index=True,
    )
    product_id = fields.Many2one(
        'product.product', string='Output Product', required=True,
        domain=[('type', 'in', ['product', 'consu'])],
    )
    actual_qty = fields.Float(string='Actual Qty', required=True, digits=(16, 3))
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure')
    yield_pct = fields.Float(
        string='Yield %', compute='_compute_yield_pct', store=True, digits=(5, 2),
        group_operator='avg',
    )

    # Related fields stored for pivot/group-by without joining through yield_id
    batch_date = fields.Date(related='yield_id.batch_date', store=True, index=True)
    stage = fields.Selection(related='yield_id.stage', store=True, index=True)
    input_qty = fields.Float(related='yield_id.input_qty', store=True)

    @api.depends('actual_qty', 'uom_id', 'yield_id.input_qty', 'yield_id.input_uom_id')
    def _compute_yield_pct(self):
        for line in self:
            if line.yield_id.input_qty:
                if (line.uom_id and line.yield_id.input_uom_id
                        and line.uom_id.category_id
                            == line.yield_id.input_uom_id.category_id):
                    actual = line.uom_id._compute_quantity(
                        line.actual_qty, line.yield_id.input_uom_id
                    )
                else:
                    actual = line.actual_qty
                line.yield_pct = actual / line.yield_id.input_qty * 100.0
            else:
                line.yield_pct = 0.0

    @api.constrains('actual_qty')
    def _check_positive_qty(self):
        for line in self:
            if line.actual_qty <= 0:
                raise ValidationError(_(
                    "Output quantity must be greater than zero (line: %s).", line.product_id.name
                ))

    @api.constrains('uom_id', 'yield_id')
    def _check_uom_category(self):
        for line in self:
            if not line.uom_id or not line.yield_id.input_uom_id:
                continue
            if line.uom_id.category_id != line.yield_id.input_uom_id.category_id:
                raise ValidationError(_(
                    "Output UoM '%(out)s' (%(out_cat)s) is in a different category than the "
                    "input UoM '%(inp)s' (%(inp_cat)s). Yield %% and mass balance will be "
                    "numerically incorrect. Use a UoM in the same category, or leave the "
                    "output UoM blank to record it without mass-balance validation.",
                    out=line.uom_id.name, out_cat=line.uom_id.category_id.name,
                    inp=line.yield_id.input_uom_id.name,
                    inp_cat=line.yield_id.input_uom_id.category_id.name,
                ))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            parent = self.env['famoil.batch.yield'].browse(vals.get('yield_id'))
            if parent.state == 'confirmed':
                raise UserError(_(
                    "Cannot add output lines to a confirmed yield record. "
                    "Reset to draft first."
                ))
        return super().create(vals_list)

    def write(self, vals):
        # Block re-parenting a line into or out of a confirmed record
        if 'yield_id' in vals:
            new_parent = self.env['famoil.batch.yield'].browse(vals['yield_id'])
            if new_parent.state == 'confirmed':
                raise UserError(_(
                    "Cannot move an output line into a confirmed yield record."
                ))
        for rec in self.filtered(lambda r: r.yield_id.state == 'confirmed'):
            raise UserError(_(
                "Cannot modify output lines of a confirmed yield record. "
                "Reset to draft first."
            ))
        return super().write(vals)

    def unlink(self):
        for rec in self:
            if rec.yield_id.state == 'confirmed':
                raise UserError(_(
                    "Cannot delete output lines of a confirmed yield record. "
                    "Reset to draft first."
                ))
        return super().unlink()

    @api.onchange('product_id')
    def _onchange_product(self):
        if self.product_id:
            self.uom_id = self.product_id.uom_id
