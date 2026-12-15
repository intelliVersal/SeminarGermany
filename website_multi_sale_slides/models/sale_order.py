# -*- coding: utf-8 -*-
import logging
from datetime import timedelta

from odoo import models, fields, _
from odoo.tools import email_normalize

_logger = logging.getLogger(__name__)


class SaleOrderInherit(models.Model):
    _inherit = "sale.order"

    @staticmethod
    def _parse_members_from_kwargs(kwargs):
        """
        Rebuild the {index: {'name': ..., 'email': ...}} dict expected by
        create_member_contacts() out of the flat name_0/email_0, name_1/email_1, ...
        fields the participant modal submits (see slides_course_join.js).
        There is no 'members' kwarg sent by the frontend — looking for one
        directly (as the previous code did) silently returns no members at all.
        """
        members = {}
        for key, value in kwargs.items():
            if not key.startswith('name_'):
                continue
            index = key[len('name_'):]
            email = (kwargs.get(f'email_{index}') or '').strip()
            name = (value or '').strip()
            if name or email:
                members[index] = {'name': name, 'email': email}
        return members

    def _cart_find_product_line(
        self, product_id, uom_id=None, linked_line_id=False, no_variant_attribute_value_ids=None, **kwargs
    ):
        """
        Never merge a course "Add to Cart" into a pre-existing cart line for
        the same course. Base website_sale only matches existing lines by
        product + uom — it has no concept of "members". If a course line is
        already sitting in the cart (e.g. an earlier, separate purchase batch
        for different participants), the default matching would silently bump
        that old line's quantity instead of creating a new one, breaking the
        qty <-> members invariant _verify_updated_quantity depends on.

        (Duplicate-submission protection lives in _create_new_cart_line
        instead of here — going through the "existing line" path in
        _cart_add() would ADD the new quantity on top of the existing one,
        doubling it instead of leaving it alone.)
        """
        product = self.env['product.product'].browse(product_id)
        if product.service_tracking == 'course':
            return self.env['sale.order.line']
        return super()._cart_find_product_line(
            product_id, uom_id=uom_id, linked_line_id=linked_line_id,
            no_variant_attribute_value_ids=no_variant_attribute_value_ids, **kwargs
        )

    def _verify_updated_quantity(self, order_line, product_id, new_qty, uom_id, **kwargs):
        """
        Override: allow quantity updates on course lines when members are provided.
        website_sale_slides forbids qty > 1 on course lines outright
        (checking `product.service_tracking == 'course'` — NOT `product.type`,
        which never equals 'course'). We bypass that restriction here and
        apply our own member-count-based validation instead.
        """
        product = self.env['product.product'].browse(product_id)
        members = self._parse_members_from_kwargs(kwargs)
        valid_qty = len(members) + len(order_line.member_ids)

        # Only enforce the qty<->members match when this specific call actually
        # carried participant data. If `members` is empty, don't block/reduce
        # the quantity — this is a safety net: a call with no participant data
        # at all (e.g. a stray retry, or any other request that reaches this
        # hook without the modal's fields) should never be able to wipe out an
        # otherwise-valid line by forcing its quantity down to 0.
        if product.service_tracking == 'course' and members and new_qty != valid_qty:
            return valid_qty, _('You can only add a course for each member in your cart.')

        if any(
            member in order_line.create_member_contacts(members)
            for member in order_line.member_ids
        ):
            return len(order_line.member_ids), _('Some of users are already members of this course.')

        # Bypass website_sale_slides's own restriction (qty > 1 forbidden for
        # course products) by calling its parent directly via MRO.
        try:
            from odoo.addons.website_sale_slides.models.sale_order import SaleOrder as WSSaleOrder
            return super(WSSaleOrder, self)._verify_updated_quantity(
                order_line, product_id, new_qty, uom_id, **kwargs
            )
        except (ImportError, AttributeError, TypeError):
            return super()._verify_updated_quantity(order_line, product_id, new_qty, uom_id, **kwargs)

    def _create_new_cart_line(self, product_id, quantity, uom_id, **kwargs):
        """
        Hook for brand-new cart lines. Replaces the old `_cart_update()`
        override, which doesn't exist anywhere in this Odoo version's
        sale/website_sale (it was split into `_cart_add()` /
        `_cart_update_line_quantity()` / `_create_new_cart_line()` /
        `_cart_update_order_line()`), so that old override never actually ran.

        Duplicate-submission guard: if an identical course line (same
        product) was created on this order in the last few seconds, reuse it
        instead of creating another one. This has been observed to happen
        for a single user click — the browser sends one request, but a
        database-level concurrent-update conflict causes Odoo's own retry
        mechanism / a duplicate underlying request to run this hook twice,
        which otherwise doubles both the line and the price.
        """
        product = self.env['product.product'].browse(product_id)
        if product.service_tracking == 'course':
            recent_cutoff = fields.Datetime.now() - timedelta(seconds=15)
            duplicate_line = self.order_line.filtered(
                lambda l: l.product_id.id == product_id
                and l.create_date
                and l.create_date >= recent_cutoff
            ).sorted('id', reverse=True)[:1]
            if duplicate_line:
                # Still (re-)attach channel/members in case this particular
                # call happens to carry more complete data than the one that
                # actually created the line.
                self._attach_channel_and_members(duplicate_line, kwargs)
                return duplicate_line

        order_line = super()._create_new_cart_line(product_id, quantity, uom_id, **kwargs)
        self._attach_channel_and_members(order_line, kwargs)
        return order_line

    def _cart_update_order_line(self, order_line, quantity, **kwargs):
        """Hook for updates to an EXISTING cart line — same attach logic."""
        order_line = super()._cart_update_order_line(order_line, quantity, **kwargs)
        self._attach_channel_and_members(order_line, kwargs)
        return order_line

    def _attach_channel_and_members(self, order_line, kwargs):
        # kwargs values always arrive as strings from the HTTP/JSON-RPC layer —
        # browse() needs an int. Passing the raw string silently fails to match
        # any record (exists() comes back empty) instead of raising.
        try:
            channel_id_value = int(kwargs.get('channel_id') or 0)
        except (TypeError, ValueError):
            channel_id_value = 0
        channel_id = self.env['slide.channel'].sudo().browse(channel_id_value).exists()
        if not order_line or not channel_id:
            return
        order_line.sudo().slide_channel_id = channel_id.id
        members = self._parse_members_from_kwargs(kwargs)
        if members:
            member_ids = order_line.create_member_contacts(members)
            order_line.sudo().member_ids = order_line.sudo().member_ids | member_ids

    def _action_confirm(self):
        """
        On order confirm:
          - Lines with no members → add the SO partner to the channel directly.
          - Lines with members    → invite each member to the related channel.
        """
        result = super()._action_confirm()

        so_lines = self.env['sale.order.line'].sudo().search([('order_id', 'in', self.ids)])
        products = so_lines.mapped('product_id')
        related_channels = self.env['slide.channel'].sudo().search(
            [('product_id', 'in', products.ids), ('enroll', '=', 'payment')]
        )
        channel_products = related_channels.mapped('product_id')

        channels_per_so = {sale_order: self.env['slide.channel'] for sale_order in self}
        for so_line in so_lines.filtered(lambda l: len(l.member_ids) == 0):
            if so_line.product_id in channel_products:
                for related_channel in related_channels:
                    if related_channel.product_id == so_line.product_id:
                        channels_per_so[so_line.order_id] |= related_channel

        for sale_order, channels in channels_per_so.items():
            channels.sudo()._action_add_members(sale_order.partner_id)

        for so_line in so_lines.filtered(lambda l: len(l.member_ids) != 0):
            line_channels = self.env['slide.channel'].sudo().search(
                [('product_id', '=', so_line.product_id.id), ('enroll', '=', 'payment')]
            )
            for channel in line_channels:
                channel.sudo().invite_members(so_line.member_ids)

        return result


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    slide_channel_id = fields.Many2one("slide.channel", string="Slide Channel")
    member_ids = fields.Many2many("res.partner", string="Members")

    def create_member_contacts(self, members):
        """Create or fetch res.partner records for each member dict and link them.

        Existing contacts are matched by normalized email (case/format-insensitive)
        so a member who already has a res.partner record gets reused instead of
        a duplicate contact being created every time.

        Runs entirely in sudo: this is called from the website checkout flow,
        where `self.env` is the logged-in/portal visitor's OWN environment —
        NOT elevated. A visitor legitimately has no read access to another
        person's res.partner record under normal Odoo record rules (portal
        users can only see their own related contacts), so searching for or
        linking to an EXISTING contact that belongs to somebody else (e.g. a
        friend/colleague being registered as a course participant) raises
        AccessError unless explicitly elevated here. This is intentional,
        controlled elevation for a specific, narrow purpose (resolving
        participant contacts the buyer names), not a general permission relaxation.

        Each member is processed independently — one member's contact lookup
        failing (e.g. an unexpected access/data issue) must not prevent the
        other members in the same batch from being resolved.
        """
        PartnerSudo = self.env['res.partner'].sudo()
        member_ids = self.env['res.partner']

        for _key, member_data in members.items():
            try:
                name = member_data.get('name')
                raw_email = member_data.get('email', '')
                email = email_normalize(raw_email)
                if not email:
                    continue

                contact = PartnerSudo.search([('email', '=ilike', email)], limit=1)
                if not contact:
                    contact = PartnerSudo.create({
                        'name': name or email,
                        'email': email,
                        'company_id': self.company_id.id or self.env.company.id,
                    })
                member_ids += contact
            except Exception:
                # Don't let one member's lookup/creation failure take the
                # whole batch down — the rest should still get attached.
                _logger.exception(
                    "website_multi_sale_slides: failed to resolve contact for "
                    "member %r on line %s", member_data, self.id,
                )
                continue

        buyer_partner = self.env.user.partner_id
        child_ids = [
            (4, partner.id)
            for partner in member_ids
            if partner.id != buyer_partner.id
        ]
        if child_ids:
            try:
                buyer_partner.sudo().write({'child_ids': child_ids})
            except Exception:
                # Non-critical: the members are already correctly resolved
                # and will still be attached/invited even if linking them as
                # "child contacts" on the buyer's own partner record fails.
                _logger.exception(
                    "website_multi_sale_slides: failed to link child contacts "
                    "%r on buyer partner %s", child_ids, buyer_partner.id,
                )

        return member_ids

    def action_view_members(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("contacts.action_contacts")
        member_ids = self.member_ids
        action['domain'] = [('id', 'in', member_ids.ids)]

        if len(member_ids) > 1:
            action['views'] = [
                (self.env.ref('base.view_partner_tree').id, 'list'),
                (self.env.ref('base.view_partner_form').id, 'form'),
            ]
        elif member_ids:
            action['views'] = [(self.env.ref('base.view_partner_form').id, 'form')]
            action['res_id'] = member_ids.id

        action['context'] = {}
        return action
