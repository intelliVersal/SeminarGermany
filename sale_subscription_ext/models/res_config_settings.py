# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, SUPERUSER_ID, _
from odoo.exceptions import UserError

class ResCompany(models.Model):
    _inherit = 'website'

    subscription_template_id = fields.Many2one('mail.template', string="Subscription Order Template", domain="[('model_id.model', '=', 'sale.order')]")


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    subscription_template_id = fields.Many2one('mail.template', string="Subscription Order Template", related='website_id.subscription_template_id', readonly=False)
