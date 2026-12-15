# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.

from odoo import fields, models

class MailTemplate(models.Model):

    _inherit = "mail.template"

    company_id = fields.Many2one(
        "res.company",
        default=lambda self: self.env.company,
        ondelete="set null",
    )

    model_char=fields.Char('Model Name',related='model_id.model')

    template_type = fields.Selection([
        ('quotation', 'Quotation'),
        ('confirm', 'Confirm'),('cancel', 'Cancel')])
