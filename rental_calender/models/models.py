# -*- coding: utf-8 -*-
from odoo import models, fields, api


class SaleOrderInh(models.Model):
    _inherit = 'sale.order'

    custom_card_name = fields.Char(string="Customer", compute="_compute_custom_card_name", store=True)

    @api.depends('partner_id')
    def _compute_custom_card_name(self):
        for record in self:
            if record.partner_id.parent_id:
                record.custom_card_name = record.partner_id.parent_id.name + ',' + record.name
            elif record.partner_id:
                record.custom_card_name = record.partner_id.name + ',' + record.name
            else:
                record.custom_card_name = ""

    @api.model
    def get_view_id(self):
        view = self.env.ref('sale_renting.rental_order_primary_form_view').id
        action = self.env['ir.actions.act_window']._for_xml_id('sale_renting.action_create_rental_order')
        action['views'] = [[view, 'form']]
        action['view_mode'] = 'form'
        return action

class RentalSchedule(models.Model):
    _inherit = "sale.order.line"
    _rec_name = 'custom_card_name'

    custom_card_name = fields.Char(string="Customer",)

    def _select(self):
        return super()._select() + ",s.custom_card_name as custom_card_name"


class ProductCategoryInh(models.Model):
    _inherit = 'product.category'

    color = fields.Integer(string='Color Index')
