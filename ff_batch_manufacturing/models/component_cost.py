from odoo import api, fields, models


class MrpBomLine(models.Model):
    _inherit = 'mrp.bom.line'

    ff_component_cost_currency_id = fields.Many2one(
        'res.currency', compute='_compute_ff_component_cost',
    )
    ff_component_unit_cost = fields.Float(
        string='Unit Cost (Company Currency)', compute='_compute_ff_component_cost',
        digits='Product Cost', min_display_digits='Product Cost',
    )
    ff_component_line_cost = fields.Float(
        string='Line Cost', compute='_compute_ff_component_cost',
        digits='Product Cost', min_display_digits='Product Cost',
    )

    @api.depends('product_id', 'product_id.standard_price', 'product_qty', 'uom_id', 'company_id')
    def _compute_ff_component_cost(self):
        for line in self:
            company = line.company_id or self.env.company
            product = line.product_id.with_company(company)
            line.ff_component_cost_currency_id = company.currency_id
            line.ff_component_unit_cost = product.standard_price if product else 0.0
            quantity = line.uom_id._compute_quantity(
                line.product_qty, product.uom_id,
            ) if product and line.uom_id else 0.0
            line.ff_component_line_cost = line.ff_component_unit_cost * quantity


class StockMove(models.Model):
    _inherit = 'stock.move'

    ff_component_cost_currency_id = fields.Many2one(
        'res.currency', compute='_compute_ff_component_cost',
    )
    ff_component_unit_cost = fields.Float(
        string='Unit Cost (Company Currency)', compute='_compute_ff_component_cost',
        digits='Product Cost', min_display_digits='Product Cost',
    )
    ff_component_line_cost = fields.Float(
        string='Line Cost', compute='_compute_ff_component_cost',
        digits='Product Cost', min_display_digits='Product Cost',
    )

    @api.depends(
        'product_id', 'product_id.standard_price', 'product_id.uom_id',
        'company_id', 'uom_id', 'quantity', 'product_uom_qty', 'state',
    )
    def _compute_ff_component_cost(self):
        has_valuation = 'value' in self.env['stock.move']._fields
        for move in self:
            company = move.company_id or self.env.company
            product = move.product_id.with_company(company)
            move.ff_component_cost_currency_id = company.currency_id
            unit_cost = product.standard_price if product else 0.0
            quantity = 0.0
            if product and move.uom_id:
                move_quantity = move.quantity or move.product_uom_qty
                quantity = move.uom_id._compute_quantity(
                    move_quantity, product.uom_id,
                )

            line_cost = unit_cost * quantity
            if move.state == 'done' and has_valuation and quantity:
                # A completed component move carries the actual inventory
                # valuation when stock_account is installed. Raw consumption
                # values are negative, so display their absolute cost.
                line_cost = abs(move.value)
                unit_cost = line_cost / quantity

            move.ff_component_unit_cost = unit_cost
            move.ff_component_line_cost = line_cost
