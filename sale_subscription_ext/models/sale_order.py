# -*- coding: utf-8 -*-
import datetime

from odoo import models, fields, api
from collections import defaultdict


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    mailbox_company_name = fields.Char('Firmennamen am Briefkasten')
    contact_person = fields.Char('Ansprechpartner')
    letter_forwarding_option = fields.Selection([('email', 'Email'), ('brief', 'Brief'), ('abholung', 'Abholung')], string='Briefweiterleitung')
    email_for_letters = fields.Char('Email zur Briefweiterleitung')
    post_address_letters = fields.Text('Postadresse zur Briefweiterleitung')
    local_phone_number = fields.Selection([('yes', 'Yes'), ('no', 'No (standard)')],
                                         string='Lokale Telefonnummer')

    rent_number = fields.Char('Telefonnummer (gemietet)')
    forwarding_number = fields.Char('Telefonische Weiterleitung auf:')
    advertising = fields.Text('Werbung')
    other_info_extra = fields.Text('Sonstige Informationen')
    customer_phone = fields.Char(related='partner_id.phone', string='Customer Phone')

    def _get_confirmation_template(self):
        """ Get the mail template sent on SO confirmation (or for confirmed SO's).

        :return: `mail.template` record or None if default template wasn't found
        """
        self.ensure_one()
        if self.subscription_state and self.website_id and self.website_id.subscription_template_id:
            return self.website_id.subscription_template_id

        return super(SaleOrder, self)._get_confirmation_template()

class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    def _can_be_edited_on_portal(self):
        res = super()._can_be_edited_on_portal() or (self.product_id and self.product_id.sale_ok)
        return res

    # v19 upgrade
    # def create_options(self):
    #     values = {
    #         'product_id': self.product_id.id,
    #         'order_id': self.order_id.id,
    #         'quantity': self.product_uom_qty,
    #         'uom_id': self.product_uom.id,
    #         'price_unit': self.price_unit,
    #         'discount': self.discount,
    #         'sequence': self.sequence,
    #     }
    #     option = self.env['sale.order.option'].create(values)
    #     option.uom_id = self.product_uom.id
    #     option.price_unit = self.price_unit
    #     option.discount = self.discount
    #     option.sequence = self.sequence
