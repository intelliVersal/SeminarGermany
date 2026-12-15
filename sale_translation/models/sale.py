
from odoo import api, fields, models, SUPERUSER_ID, _
class SaleOrder(models.Model):
    _inherit = 'sale.order'
    
    def _notify_get_recipients_groups(self, msg_vals=None):
        """ Give access button to users and portal customer as portal is integrated
        in sale. Customer and portal group have probably no right to see
        the document so they don't have the access button. """
        groups = super()._notify_get_recipients_groups(msg_vals=msg_vals)
        if not self:
            return groups

        self.ensure_one()
        if self._context.get('proforma'):
            for group in [g for g in groups if g[0] in ('portal_customer', 'portal', 'follower', 'customer')]:
                group[2]['has_button_access'] = False
            return groups
        local_msg_vals = dict(msg_vals or {})

        # portal customers have full access (existence not granted, depending on partner_id)
        try:
            customer_portal_group = next(group for group in groups if group[0] == 'portal_customer')
        except StopIteration:
            pass
        else:
            access_opt = customer_portal_group[2].setdefault('button_access', {})
            is_tx_pending = self.get_portal_last_transaction().state == 'pending'
            if self._has_to_be_signed(include_draft=True):
                if self._has_to_be_paid():
                    if self.partner_id.lang == 'de_DE':
                        access_opt['title'] = _("Angebot online ansehen")
                    else:
                        access_opt['title'] = _("View Quotation") if is_tx_pending else _("Sign & Pay Quotation")
                else:
                    access_opt['title'] = _("Accept & Sign Quotation")
                    if self.partner_id.lang == 'de_DE':
                        access_opt['title'] = _("Angebot online ansehen")
                    if self.partner_id.lang == 'en_US':
                        access_opt['title'] = _("View offer online")
            elif self._has_to_be_paid(include_draft=True) and not is_tx_pending:
                if self.partner_id.lang == 'de_DE':
                        access_opt['title'] = _("Angebot online ansehen")
                if self.partner_id.lang == 'en_US':    
                    access_opt['title'] = _("Accept & Pay Quotation")
            elif self.state in ('draft', 'sent'):
                if self.partner_id.lang == 'de_DE':
                        access_opt['title'] = _("Angebot online ansehen")
                if self.partner_id.lang == 'en_US':
                    access_opt['title'] = _("View Quotation")

        # enable followers that have access through portal
        follower_group = next(group for group in groups if group[0] == 'follower')
        follower_group[2]['active'] = True
        follower_group[2]['has_button_access'] = True
        access_opt = follower_group[2].setdefault('button_access', {})
        if self.state in ('draft', 'sent'):
            if self.partner_id.lang == 'de_DE':
                access_opt['title'] = _("Angebot online ansehen")
            if self.partner_id.lang == 'en_US':
                access_opt['title'] = _("View Quotation")
        else:
            if self.partner_id.lang == 'de_DE':
                access_opt['title'] = _("Bestellung ansehen")
            else:
                access_opt['title'] = _("View Order")
        access_opt['url'] = self._notify_get_action_link('view', **local_msg_vals)

        return groups
