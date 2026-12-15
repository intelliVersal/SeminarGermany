# -*- coding: utf-8 -*-
from odoo import models, tools, fields, api, _
from odoo.http import request


class BaseModel(models.AbstractModel):
    _inherit = 'base'

    @api.depends_context('allowed_company_ids')
    def get_model_comapany(self, messag_id, activeCompanyIds):
        data = {'allow': False}
        if not activeCompanyIds:
            activeCompanyIds = []
        if not self:
            data.update({'allow': False})
        if self._fields.get('company_id') and not self.company_id:
            data.update({'allow': True})
        if self._fields.get('company_id') and self.company_id and self.company_id.id in activeCompanyIds:
            data.update({'allow': True, 'company_id': self.company_id.name})
        if self._fields.get('company_id') and self.company_id and self.company_id.id not in activeCompanyIds:
            data.update({'allow': False, 'company_id': self.company_id.name})
        if not self._fields.get('company_id'):
            data.update({'allow': True})
            messag = self.env['mail.message'].browse(messag_id)
            if messag:
                if messag.author_id.user_id and messag.author_id.user_id.company_id and \
                        messag.author_id.user_id.company_id.id not in activeCompanyIds:
                    data.update({'allow': False, 'company_id': messag.author_id.user_id.company_id.name})
                if messag.author_id.user_id and messag.author_id.user_id.company_id and \
                        messag.author_id.user_id.company_id.id in activeCompanyIds:
                    data.update({'allow': True, 'company_id': messag.author_id.user_id.company_id.name})
        return data


class MessageInherit(models.Model):
    _inherit = 'mail.message'

    def _message_notification_format(self):
        """
        Override to append the company name to res_model_name in notification format.
        In Odoo 19, _message_notification_format() may have changed its signature/behavior,
        but the pattern of calling super() and enriching results remains the same.
        """
        res = super(MessageInherit, self)._message_notification_format()
        for rec in res:
            rec['res_model_name'] = (rec.get('res_model_name') or '') + self.browse(rec.get('id')).get_company_name()
        return res

    def get_company_name(self):
        """Return formatted company name string for the message's related record."""
        if self.model and self.res_id:
            try:
                record = self.env[self.model].browse(self.res_id)
                if record.exists() and record._fields.get('company_id') and record.company_id:
                    return ' (' + record.company_id.name + ') '
            except Exception:
                pass
        return ''


class ChannelInherit(models.Model):
    _inherit = 'discuss.channel'

    def channel_fetch_preview(self):
        """
        Return the last message of the given channels,
        filtering by the current user's active company context.
        """
        if not self:
            return []
        channels_last_message_ids = self._channel_last_message_ids()
        channels_preview = dict((r['message_id'], r) for r in channels_last_message_ids)
        last_messages_ids = self.env['mail.message'].browse(list(channels_preview.keys()))
        filtered_messages_ids = last_messages_ids.filtered(
            lambda m: m.author_id.user_id and
                      self.env.user.company_id in m.author_id.user_id.company_ids
        )
        last_messages = filtered_messages_ids.message_format()
        for message in last_messages:
            channel = channels_preview[message['id']]
            del channel['message_id']
            channel['last_message'] = message
        return []
