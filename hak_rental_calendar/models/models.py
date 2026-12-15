from odoo import models, fields, api

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    # Many2many field carrying the sale order lines (used in Gantt popover)
    sale_order_line = fields.Many2many(
        'sale.order.line',
        'sale_order_line_rel',
        'line_id',
        'related_line_id',
        string='Products Line',
        compute='_get_products',
    )

    # Convenience Many2many: exposes the full order.line recordset directly
    sale_products = fields.Many2many(
        'sale.order.line',
        'sale_products_rel',
        'line_id',
        'related_line_id',
        string='Products',
        compute='_get_sale_products',
    )

    @api.depends('order_id.order_line')
    def _get_products(self):
        for rec in self:
            rec.sale_order_line = rec.order_id.order_line

    @api.depends('order_id.order_line')
    def _get_sale_products(self):
        for rec in self:
            rec.sale_products = rec.order_id.order_line