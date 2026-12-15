# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.

from odoo import models, fields, api


class ResCompany(models.Model):
    _inherit = 'res.company'

    sh_planned_table = fields.Integer(default=10)
    sh_all_table = fields.Integer(default=10)
    sh_completed_table = fields.Integer(default=10)
    sh_due_table = fields.Integer(default=10)
    sh_cancel_table = fields.Integer(default=10)
    sh_display_multi_user = fields.Boolean()
    sh_display_all_activities_counter = fields.Boolean(default=True)
    sh_display_planned_activities_counter = fields.Boolean(default=True)
    sh_display_completed_activities_counter = fields.Boolean(default=True)
    sh_display_overdue_activities_counter = fields.Boolean(default=True)
    sh_display_cancelled_activities_counter = fields.Boolean(default=True)
    sh_display_all_activities_table = fields.Boolean(default=True)
    sh_display_planned_activities_table = fields.Boolean(default=True)
    sh_display_completed_activities_table = fields.Boolean(default=True)
    sh_display_overdue_activities_table = fields.Boolean(default=True)
    sh_display_cancelled_activities_table = fields.Boolean(default=True)
    sh_display_activity_reminder = fields.Boolean(default=True)
    sh_document_model = fields.Boolean()
    sh_document_model_ids = fields.Many2many(
        'ir.model', string="Document Models")


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    sh_planned_table = fields.Integer(
        related='company_id.sh_planned_table', readonly=False)
    sh_all_table = fields.Integer(
        related='company_id.sh_all_table', readonly=False)
    sh_completed_table = fields.Integer(
        related='company_id.sh_completed_table', readonly=False)
    sh_due_table = fields.Integer(
        related='company_id.sh_due_table', readonly=False)
    sh_cancel_table = fields.Integer(
        related='company_id.sh_cancel_table', readonly=False)
    sh_display_multi_user = fields.Boolean(
        related='company_id.sh_display_multi_user', readonly=False)
    sh_display_all_activities_counter = fields.Boolean(
        related='company_id.sh_display_all_activities_counter', readonly=False)
    sh_display_planned_activities_counter = fields.Boolean(
        related='company_id.sh_display_planned_activities_counter', readonly=False)
    sh_display_completed_activities_counter = fields.Boolean(
        related='company_id.sh_display_completed_activities_counter', readonly=False)
    sh_display_overdue_activities_counter = fields.Boolean(
        related='company_id.sh_display_overdue_activities_counter', readonly=False)
    sh_display_cancelled_activities_counter = fields.Boolean(
        related='company_id.sh_display_cancelled_activities_counter', readonly=False)
    sh_display_all_activities_table = fields.Boolean(
        related='company_id.sh_display_all_activities_table', readonly=False)
    sh_display_planned_activities_table = fields.Boolean(
        related='company_id.sh_display_planned_activities_table', readonly=False)
    sh_display_completed_activities_table = fields.Boolean(
        related='company_id.sh_display_completed_activities_table', readonly=False)
    sh_display_overdue_activities_table = fields.Boolean(
        related='company_id.sh_display_overdue_activities_table', readonly=False)
    sh_display_cancelled_activities_table = fields.Boolean(
        related='company_id.sh_display_cancelled_activities_table', readonly=False)
    sh_display_activity_reminder = fields.Boolean(
        related='company_id.sh_display_activity_reminder', readonly=False)
    sh_document_model = fields.Boolean(
        related='company_id.sh_document_model', readonly=False)
    sh_document_model_ids = fields.Many2many(
        'ir.model', related='company_id.sh_document_model_ids',
        readonly=False, string="Document Models")

    def action_update_activity_data(self):
        """
        Recompute sh_state on all existing mail.activity records.
        Used to migrate legacy activity records after module upgrade.
        """
        activities = self.env['mail.activity'].with_context(
            active_test=False).search([])
        for activity in activities:
            state = 'overdue'
            if activity.active:
                if activity.date_deadline and \
                        activity.date_deadline >= fields.Date.today():
                    state = 'planned'
                elif activity.date_deadline and \
                        activity.date_deadline == fields.Date.today():
                    state = 'today'
            else:
                if hasattr(activity, 'activity_cancel') and \
                        activity.activity_cancel:
                    state = 'cancel'
                elif hasattr(activity, 'activity_done') and \
                        activity.activity_done:
                    state = 'done'
            activity.sudo().write({'sh_state': state})

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Update Complete',
                'message': 'Old activity data has been updated successfully.',
                'type': 'success',
                'sticky': False,
            }
        }