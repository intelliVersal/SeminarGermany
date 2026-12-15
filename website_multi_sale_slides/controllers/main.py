# -*- coding: utf-8 -*-
import logging

from odoo import http
from odoo.http import request
from odoo.addons.website_sale.controllers.main import WebsiteSale

_logger = logging.getLogger(__name__)


class CustomWebsiteSale(WebsiteSale):

    def _get_mandatory_fields_shipping(self, country_id=False):
        """
        Remove phone, street, zip and city from the mandatory shipping fields
        so buyers of digital courses are not blocked by unnecessary address data.
        Compatible with Odoo 19 checkout flow.
        """
        mandatory_fields = super()._get_mandatory_fields_shipping(country_id)
        for field in ('phone', 'street', 'zip', 'city'):
            if field in mandatory_fields:
                mandatory_fields.remove(field)
        return mandatory_fields

    @http.route(
        '/shop/cart/members',
        type='jsonrpc',
        auth='public',
        methods=['POST'],
        csrf=True,
        website=True,
    )
    def attach_course_members(self, product_id=None, channel_id=None, members=None, **kw):
        """
        Directly attach participant data (channel + members) to a specific
        cart line. Deliberately independent from Odoo's cart-add internals
        (_cart_add / _verify_updated_quantity / _create_new_cart_line) —
        those go through several layers (quantity validation, line matching,
        discount/price recompute) where custom kwargs can fail to survive
        end-to-end. This endpoint does one simple, direct write instead, and
        is called by the frontend right after cartService.add() confirms
        success, so there's no dependency on custom fields making it through
        Odoo's own request pipeline.

        :param int product_id: the product just added — used to find the
                                target line (cartService.add() does not
                                return the created line's id directly).
        :param int channel_id: the slide.channel this course line is for.
        :param list members: [{'name': ..., 'email': ...}, ...]
        """
        order_sudo = getattr(request, 'cart', False)
        if not order_sudo:
            # Fallback: request.cart is set by website_sale's ir_http override
            # only when the route goes through the full website request
            # pipeline (website=True is required for that lazy property to be
            # populated). Belt-and-braces in case it's still missing for any
            # reason — fetch the visitor's current cart directly instead.
            try:
                order_sudo = request.website._get_and_cache_current_cart()
            except Exception:
                order_sudo = False
        if not order_sudo:
            _logger.warning("attach_course_members: no active cart in session")
            return {'success': False, 'error': 'no_active_cart'}

        try:
            product_id = int(product_id)
        except (TypeError, ValueError):
            return {'success': False, 'error': 'invalid_product_id'}

        # The course-specific _cart_find_product_line/_create_new_cart_line
        # logic never merges DIFFERENT course purchases into one line, so the
        # target is simply the most recent (highest id) line for this
        # product in the current cart.
        candidate_lines = order_sudo.order_line.filtered(
            lambda l: l.product_id.id == product_id
        ).sorted('id', reverse=True)
        line = candidate_lines[:1]
        if not line:
            _logger.warning(
                "attach_course_members: no unattached line for product %s in cart %s",
                product_id, order_sudo.id,
            )
            return {'success': False, 'error': 'line_not_found'}

        try:
            channel_id = int(channel_id)
        except (TypeError, ValueError):
            channel_id = 0
        channel = request.env['slide.channel'].sudo().browse(channel_id).exists()
        if not channel:
            _logger.warning("attach_course_members: channel %s not found", channel_id)
            return {'success': False, 'error': 'channel_not_found'}

        members_dict = {
            str(i): {'name': (m or {}).get('name', ''), 'email': (m or {}).get('email', '')}
            for i, m in enumerate(members or [])
        }

        line_sudo = line.sudo()
        line_sudo.slide_channel_id = channel.id
        member_partners = line_sudo.create_member_contacts(members_dict)
        line_sudo.member_ids = member_partners

        _logger.info(
            "attach_course_members: line=%s channel=%s members_attached=%s",
            line.id, channel.id, member_partners.mapped('name'),
        )

        return {
            'success': True,
            'line_id': line.id,
            'member_ids': member_partners.ids,
            'member_count': len(member_partners),
        }
