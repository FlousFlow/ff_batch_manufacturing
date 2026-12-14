from odoo import fields, models


class ProductProduct(models.Model):
    _inherit = 'product.product'

    standard_price = fields.Float(
        digits='Product Cost',
        min_display_digits='Product Cost',
    )


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    standard_price = fields.Float(
        digits='Product Cost',
        min_display_digits='Product Cost',
    )
