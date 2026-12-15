# -*- coding: utf-8 -*-
from odoo import _, api, fields, models, SUPERUSER_ID
from odoo.exceptions import UserError, ValidationError


class SalesOrder(models.Model):
    _inherit = 'sale.order'

    quotation_requested = fields.Boolean('Quotation Request?')


class Website(models.Model):
    _inherit = 'website'

    quotation_request = fields.Boolean('Quotation Request Option')
