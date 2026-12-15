# -*- coding: utf-8 -*-
# Copyright (C) Softhealer Technologies.

from odoo import fields, models, _
from odoo.exceptions import UserError

FIELD_TYPES = [(key, key) for key in sorted(fields.Field._by_type__)]


class ShCreateAction(models.Model):
    _name = 'sh.activity.dynamic.action'
    _description = 'Sh Activity Create Action'

    name = fields.Char("Action Name", required=True, index=True)
    model_id = fields.Many2one('ir.model', string='Applies To')
    sh_group_ids = fields.Many2many('res.groups', string='Groups')
    action_id = fields.Many2one('ir.actions.act_window', string="Related Action")

    def add_action_to_model(self):
        self.ensure_one()
        if self.action_id:
            raise UserError(_("Action already exists. Remove it first before adding a new one."))
        if not self.model_id:
            raise UserError(_("Please select a model before adding an action."))

        action = self.env['ir.actions.act_window'].create({
            'name': self.name,
            'res_model': 'mail.activity',
            'src_model': self.model_id.model,
            'binding_model_id': self.model_id.id,
            'binding_view_types': 'list',
            'view_mode': 'list,form',
            'domain': "[('res_model','=','%s'),('res_id','in',active_ids)]" % self.model_id.model,
            'context': "{'default_res_model_id': %d}" % self.model_id.id,
            'groups_id': [(6, 0, self.sh_group_ids.ids)] if self.sh_group_ids else [(5, 0, 0)],
        })
        self.action_id = action
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _("Action Added"),
                'message': _("Mass Activities action has been added to '%s'.") % self.model_id.name,
                'type': 'success',
                'sticky': False,
            }
        }

    def remove_action_to_model(self):
        self.ensure_one()
        if not self.action_id:
            raise UserError(_("No action linked to this record."))
        self.action_id.unlink()
        self.action_id = False
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _("Action Removed"),
                'message': _("Mass Activities action has been removed."),
                'type': 'success',
                'sticky': False,
            }
        }