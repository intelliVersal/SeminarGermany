# -*- coding: utf-8 -*-
from odoo import http, SUPERUSER_ID
from odoo.http import request
from odoo.addons.website_sale.controllers.main import WebsiteSale


class CustomWebsiteSale(WebsiteSale):

    @http.route('/request/quotation', type='http', auth="public", website=True, sitemap=False)
    def quotation_request(self, **post):
        website = request.website
        order = request.cart

        if order:
            website.sale_reset()
            order.quotation_requested = True

            template = request.env.ref(
                'website_sale_request_quote.email_template_request_a_quote'
            ).sudo()

            partners_to_notify = order.partner_id
            if order.team_id:
                partners_to_notify += order.team_id.member_ids.mapped('partner_id')

            if template:
                body_html = template._render_field(
                    'body_html', order.ids, compute_lang=True
                )[order.id]

                order.with_user(SUPERUSER_ID).message_post(
                    body=body_html,
                    message_type='comment',
                    subtype_id=request.env.ref('mail.mt_comment').id,
                    partner_ids=partners_to_notify.ids,
                    email_layout_xmlid='mail.mail_notification_layout_with_responsible_signature',
                )

            return request.render("website_sale_request_quote.request_quotation", {'website': website})

        return request.render("website.page_404")

    def _get_mandatory_billing_address_fields(self, country_sudo):
        """Override to make phone optional on billing address form."""
        mandatory_fields = super()._get_mandatory_billing_address_fields(country_sudo)
        mandatory_fields.discard('phone')
        return mandatory_fields

    def _get_mandatory_delivery_address_fields(self, country_sudo):
        """Override to make phone optional on delivery address form."""
        mandatory_fields = super()._get_mandatory_delivery_address_fields(country_sudo)
        mandatory_fields.discard('phone')
        return mandatory_fields