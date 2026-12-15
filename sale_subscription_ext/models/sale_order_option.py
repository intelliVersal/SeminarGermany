# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError

# v19 upgrade
# class SaleOrderOption(models.Model):
#     _inherit = 'sale.order.option'
#
#     @api.depends('line_id', 'order_id.order_line', 'product_id')
#     def _compute_is_present(self):
#         for option in self:
#             # option.is_present = bool(option.order_id.order_line.filtered(lambda l: l.product_id == option.product_id))
#             option.is_present = bool(option.line_id)
#
#     def add_option_to_order(self):
#         self.ensure_one()
#         order_line = super(SaleOrderOption, self).add_option_to_order()
#         order_line.discount = self.discount
#         return order_line

