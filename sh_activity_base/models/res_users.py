# -*- coding: utf-8 -*-
from odoo import models, api


class ResUsers(models.Model):
    _inherit = 'res.users'

    @api.model
    def systray_get_activities(self):
        """
        Override to inject company_id into each activity group so the frontend
        can determine whether the group belongs to an active company.
        """
        groups = super().systray_get_activities()

        # Build a mapping of model -> company_id using mail.activity
        # We group by res_model and find the company of the related record
        Activity = self.env['mail.activity'].sudo()

        for group in groups:
            model_name = group.get('model')
            if not model_name or model_name == 'mail.activity':
                group['company_id'] = False
                group['company_name'] = ''
                continue

            try:
                Model = self.env[model_name]
                # Check if the model has a company_id field
                if 'company_id' in Model._fields:
                    # Find activities for this user on this model
                    activities = Activity.search([
                        ('user_id', '=', self.env.uid),
                        ('res_model', '=', model_name),
                    ], limit=1)
                    if activities:
                        record = Model.browse(activities[0].res_id)
                        company = record.sudo().company_id
                        group['company_id'] = company.id if company else False
                        group['company_name'] = company.name if company else ''
                    else:
                        group['company_id'] = False
                        group['company_name'] = ''
                else:
                    group['company_id'] = False
                    group['company_name'] = ''
            except Exception:
                group['company_id'] = False
                group['company_name'] = ''

        return groups