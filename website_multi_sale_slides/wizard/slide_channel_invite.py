# -*- coding: utf-8 -*-
from odoo import models, _, fields
from odoo.exceptions import UserError


class SlideChannelInvite(models.TransientModel):
    _inherit = "slide.channel.invite"

    def action_invite(self):
        """
        Process the wizard and send enrollment/invitation emails.
        Supports both 'joined' (enroll) and 'invited' modes.
        Archived and already-invited members are handled gracefully.
        """
        self.ensure_one()

        if not self.send_email:
            return
        if not self.env.context.get('skip_sender_email_check') and not self.env.user.email:
            raise UserError(
                _("Unable to post message, please configure the sender's email address.")
            )
        if not self.partner_ids:
            raise UserError(_("Please select at least one recipient."))

        mail_values = []

        attendees_to_reinvite = self.env['slide.channel.partner'].search([
            ('member_status', 'in', ['invited', 'joined']),
            ('channel_id', '=', self.channel_id.id),
            ('partner_id', 'in', self.partner_ids.ids),
        ]) if self.enroll_mode else self.env['slide.channel.partner']

        channel_partners = self.channel_id._action_add_members(
            self.partner_ids - attendees_to_reinvite.partner_id,
            member_status='joined' if self.enroll_mode else 'invited',
            raise_on_access=True,
        )

        if not self.enroll_mode:
            (attendees_to_reinvite | channel_partners).last_invitation_date = fields.Datetime.now()

        for channel_partner in (attendees_to_reinvite | channel_partners):
            mail_values.append(self._prepare_mail_values(channel_partner))

        self.env['mail.mail'].sudo().create(mail_values)
        return {'type': 'ir.actions.act_window_close'}
