# -*- coding: utf-8 -*-
import logging

from odoo import models, fields, _

_logger = logging.getLogger(__name__)


class SlideChannel(models.Model):
    _inherit = "slide.channel"

    def invite_members(self, partner_ids):
        """Invite given partners as enrolled members of this channel."""
        template = self.env.ref(
            'website_slides.mail_template_slide_channel_enroll',
            raise_if_not_found=False
        )
        default_email_layout_xmlid = 'website_slides.mail_notification_channel_invite'
        invite_values = {
            'channel_id': self.id if len(self) == 1 else False,
            'enroll_mode': 'joined',
            'template_id': template and template.id or False,
            'send_email': bool(template),
            'partner_ids': partner_ids,
        }

        try:
            course_invite = (
                self.env['slide.channel.invite']
                .with_context(
                    use_template=bool(template),
                    default_email_layout_xmlid=default_email_layout_xmlid,
                    # This is a system-triggered invite (checkout confirmation), not a
                    # staff member clicking "Invite" in the backend — there is no
                    # guaranteed logged-in user with a configured email address here.
                    # Skip the sender-email guard for this automated path instead of
                    # letting it silently fail.
                    skip_sender_email_check=True,
                )
                .create(invite_values)
            )
            # Keep the sudo environment from invite_members()'s caller (channel.sudo()).
            # Do NOT use with_user(self.user_id) here — it resets su=False and runs the
            # invite as the course's Responsible user, which silently breaks enrollment
            # if that user has no email or lacks the rights to create the invite records.
            course_invite.action_invite()
        except Exception as e:
            # Log but do not crash — enrollment should not block order confirmation
            _logger.exception(
                "website_multi_sale_slides: failed to invite members %s to channel %s (%s): %s",
                partner_ids.ids, self.id, self.name, e,
            )
            self.env['ir.logging'].sudo().create({
                'name': 'website_multi_sale_slides',
                'type': 'server',
                'level': 'WARNING',
                'message': str(e),
                'path': 'slide_channel.invite_members',
                'func': 'invite_members',
                'line': '0',
                'dbname': self.env.cr.dbname,
            })
