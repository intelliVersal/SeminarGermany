# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.

from odoo import models, fields, api, _
from datetime import datetime, timedelta
import math
import logging

from odoo.exceptions import ValidationError, UserError
_logger = logging.getLogger('odoo.addons.sh_activities_management')


def default_company_id(self):
    return self.env.company


class MailActivity(models.Model):
    """ Inherited Mail Activity to add custom fields """
    _inherit = 'mail.activity'

    active = fields.Boolean(default=True)
    supervisor_id = fields.Many2one(
        'res.users', string="Supervisor", domain=[('share', '=', False)])
    sh_activity_tags = fields.Many2many(
        "sh.activity.tags", string='Activity Tags')
    state = fields.Selection(
        selection_add=[("done", "Done"), ("cancel", "Cancelled")],
        search='_search_state'
    )
    sh_state = fields.Selection([
        ('overdue', 'Overdue'), ('today', 'Today'),
        ('planned', 'Planned'), ('done', 'Done'), ('cancel', 'Cancelled')
    ])
    date_done = fields.Date("Completed Date", index=True, readonly=True)
    feedback = fields.Text("Feedback")
    text_note = fields.Char(
        "Notes In Char format", compute='_compute_html_to_char_note')
    sh_user_ids = fields.Many2many(
        'res.users', string="Assign Multi Users", domain=[('share', '=', False)])
    sh_display_multi_user = fields.Boolean(
        compute='_compute_sh_display_multi_user')
    company_id = fields.Many2one(
        'res.company', string='Company', default=default_company_id)
    color = fields.Integer('Color Index', default=0)
    sh_create_individual_activity = fields.Boolean(
        'Individual activities for multi users ?')
    sh_activity_alarm_ids = fields.Many2many(
        'sh.activity.alarm', string='Reminders')
    sh_date_deadline = fields.Datetime(
        'Reminder Due Date', default=lambda self: fields.Datetime.now())
    activity_cancel = fields.Boolean()
    activity_done = fields.Boolean()
    sh_activity_id = fields.Many2one(
        "sh.recurring.activities", ondelete="cascade")
    reference = fields.Reference(
        selection='_referenceable_models', string='Reference')

    @api.model
    def _referenceable_models(self):
        return [(m.model, m.name) for m in self.env['ir.model'].sudo().search([])]

    def action_edit_activity(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Edit Activity'),
            'res_model': 'mail.activity',
            'res_id': self.id,
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'current',
        }

    def action_view_activity(self):
        self.ensure_one()
        if not self.res_model or not self.res_id:
            raise UserError(_("No origin record found for this activity."))
        return {
            'type': 'ir.actions.act_window',
            'name': _('Origin'),
            'res_model': self.res_model,
            'res_id': self.res_id,
            'view_mode': 'form',
            'views': [(False, 'form')],
            'target': 'current',
        }

    @api.model
    def systray_get_activities(self):
        activities = super().systray_get_activities()
        model_company_map = {}
        if activities:
            res_models = [a.get('res_model') for a in activities if a.get('res_model')]
            if res_models:
                rows = self.env['mail.activity'].sudo().read_group(
                    domain=[('user_id', '=', self.env.uid), ('res_model', 'in', res_models)],
                    fields=['res_model', 'company_id'],
                    groupby=['res_model', 'company_id'],
                    lazy=False,
                )
                for row in rows:
                    model = row.get('res_model')
                    cid = row.get('company_id')
                    if model and cid:
                        cid_val = cid[0] if isinstance(cid, (list, tuple)) else cid
                        if model not in model_company_map:
                            model_company_map[model] = cid_val
        for activity in activities:
            activity['company_id'] = model_company_map.get(activity.get('res_model'), False)
        return activities

class ActivityDashboard(models.Model):
    _name = 'activity.dashboard'
    _description = 'Activity Dashboard'

    @api.model
    def sh_get_activity_types(self):
        types = self.env['mail.activity.type'].search([])
        return [{'id': t.id, 'name': t.name} for t in types]

    @api.model
    def get_user_list(self):
        users = self.env['res.users'].search(
            [('share', '=', False), ('active', '=', True)])
        return [{'id': u.id, 'name': u.name} for u in users]

    @api.model
    def get_document_models(self):
        company = self.env.company
        if not company.sh_document_model:
            return False
        models_rec = company.sh_document_model_ids
        if not models_rec:
            return False
        return [{'id': m.id, 'name': m.name} for m in models_rec]

    def _build_domain(self, filter_date, filter_user, start_date, end_date,
                      filter_supervisor, filter_model, filter_record, filter_type):
        domain = ['|', ('active', '=', True), ('active', '=', False)]
        today = fields.Date.today()

        if filter_date:
            if filter_date == 'today':
                domain += [('date_deadline', '=', today)]
            elif filter_date == 'yesterday':
                domain += [('date_deadline', '=', today - timedelta(days=1))]
            elif filter_date == 'weekly':
                week_start = today - timedelta(days=today.weekday())
                domain += [('date_deadline', '>=', week_start),
                           ('date_deadline', '<=', today)]
            elif filter_date == 'prev_week':
                week_start = today - timedelta(days=today.weekday() + 7)
                week_end = week_start + timedelta(days=6)
                domain += [('date_deadline', '>=', week_start),
                           ('date_deadline', '<=', week_end)]
            elif filter_date == 'monthly':
                domain += [('date_deadline', '>=', today.replace(day=1)),
                           ('date_deadline', '<=', today)]
            elif filter_date == 'prev_month':
                first = today.replace(day=1) - timedelta(days=1)
                domain += [('date_deadline', '>=', first.replace(day=1)),
                           ('date_deadline', '<=', first)]
            elif filter_date == 'cur_year':
                domain += [('date_deadline', '>=', today.replace(month=1, day=1)),
                           ('date_deadline', '<=', today)]
            elif filter_date == 'prev_year':
                domain += [
                    ('date_deadline', '>=', today.replace(
                        year=today.year - 1, month=1, day=1)),
                    ('date_deadline', '<=', today.replace(
                        year=today.year - 1, month=12, day=31))
                ]
            elif filter_date == 'custom' and start_date and end_date:
                domain += [('date_deadline', '>=', start_date),
                           ('date_deadline', '<=', end_date)]

        if filter_user:
            usr = self.env['res.users'].search(
                [('name', '=', filter_user)], limit=1)
            if usr:
                domain += ['|', ('user_id', '=', usr.id),
                           ('sh_user_ids', 'in', [usr.id])]

        if filter_supervisor:
            sup = self.env['res.users'].search(
                [('name', '=', filter_supervisor)], limit=1)
            if sup:
                domain += [('supervisor_id', '=', sup.id)]

        if filter_model:
            mdl = self.env['ir.model'].search(
                [('name', '=', filter_model)], limit=1)
            if mdl:
                domain += [('res_model_id', '=', mdl.id)]

        if filter_type:
            atype = self.env['mail.activity.type'].search(
                [('name', '=', filter_type)], limit=1)
            if atype:
                domain += [('activity_type_id', '=', atype.id)]

        return domain

    def _apply_user_group_filter(self, domain):
        env = self.env
        is_manager = env.user.has_group(
            'sh_activities_management.group_activity_manager')
        is_supervisor = env.user.has_group(
            'sh_activities_management.group_activity_supervisor')
        if is_manager:
            return domain
        if is_supervisor:
            return domain + [('supervisor_id', '=', env.uid)]
        return domain + ['|', ('user_id', '=', env.uid),
                         ('sh_user_ids', 'in', [env.uid])]

    def _paginate(self, records, page, limit):
        total = len(records)
        start = (page - 1) * limit
        end = start + limit
        page_records = records[start:end]
        total_pages = math.ceil(total / limit) if total else 1
        return page_records, total, total_pages

    def _render_table(self, template, acts, page, limit, table_key):
        page_recs, total, total_pages = self._paginate(acts, page, limit)
        return self.env['ir.qweb']._render(template, {
            'activities': page_recs,
            'current_page': page,
            'total_pages': total_pages,
            'total': total,
            'table_key': table_key,
            'company': self.env.company,
        })

    @api.model
    def get_sh_crm_activity_all_count_tbl(self, filter_date, filter_user,
                                           start_date, end_date, filter_supervisor,
                                           page, filter_model, filter_record, filter_type):
        domain = self._build_domain(filter_date, filter_user, start_date,
                                    end_date, filter_supervisor, filter_model,
                                    filter_record, filter_type)
        domain = self._apply_user_group_filter(domain)
        Activity = self.env['mail.activity'].with_context(active_test=False)
        all_acts = Activity.search(domain)
        planned = all_acts.filtered(lambda a: a.sh_state in ('planned', 'today'))
        completed = all_acts.filtered(lambda a: a.sh_state == 'done')
        overdue = all_acts.filtered(lambda a: a.sh_state == 'overdue')
        cancelled = all_acts.filtered(lambda a: a.sh_state == 'cancel')
        return self.env['ir.qweb']._render(
            'sh_activities_management.sh_crm_db_activity_count_box', {
                'all_activities_count': len(all_acts),
                'planned_acitvities_count': len(planned),
                'completed_activities_count': len(completed),
                'overdue_activities_count': len(overdue),
                'cancelled_activities_count': len(cancelled),
                'all_activities': ','.join(str(i) for i in all_acts.ids),
                'planned_activities': ','.join(str(i) for i in planned.ids),
                'completed_activities': ','.join(str(i) for i in completed.ids),
                'overdue_activities': ','.join(str(i) for i in overdue.ids),
                'cancelled_activities': ','.join(str(i) for i in cancelled.ids),
                'company': self.env.company,
            })

    @api.model
    def get_sh_crm_activity_todo_tbl(self, filter_date, filter_user, start_date,
                                      end_date, filter_supervisor, page,
                                      filter_model, filter_record, filter_type):
        domain = self._build_domain(filter_date, filter_user, start_date,
                                    end_date, filter_supervisor, filter_model,
                                    filter_record, filter_type)
        domain = self._apply_user_group_filter(domain)
        domain += [('sh_state', 'in', ('planned', 'today'))]
        limit = self.env.company.sh_planned_table or 10
        acts = self.env['mail.activity'].with_context(
            active_test=False).search(domain, order='date_deadline asc')
        return self._render_table(
            'sh_activities_management.sh_crm_db_activity_todo_tbl',
            acts, page, limit, 'planned')

    @api.model
    def get_sh_crm_activity_all_tbl(self, filter_date, filter_user, start_date,
                                     end_date, filter_supervisor, page,
                                     filter_model, filter_record, filter_type):
        domain = self._build_domain(filter_date, filter_user, start_date,
                                    end_date, filter_supervisor, filter_model,
                                    filter_record, filter_type)
        domain = self._apply_user_group_filter(domain)
        limit = self.env.company.sh_all_table or 10
        acts = self.env['mail.activity'].with_context(
            active_test=False).search(domain, order='date_deadline asc')
        return self._render_table(
            'sh_activities_management.sh_crm_db_activity_all_tbl',
            acts, page, limit, 'all')

    @api.model
    def get_sh_crm_activity_completed_tbl(self, filter_date, filter_user,
                                           start_date, end_date, filter_supervisor,
                                           page, filter_model, filter_record, filter_type):
        domain = self._build_domain(filter_date, filter_user, start_date,
                                    end_date, filter_supervisor, filter_model,
                                    filter_record, filter_type)
        domain = self._apply_user_group_filter(domain)
        domain += [('sh_state', '=', 'done')]
        limit = self.env.company.sh_completed_table or 10
        acts = self.env['mail.activity'].with_context(
            active_test=False).search(domain, order='date_done desc')
        return self._render_table(
            'sh_activities_management.sh_crm_db_activity_completed_tbl',
            acts, page, limit, 'completed')

    @api.model
    def get_sh_crm_activity_overdue_tbl(self, filter_date, filter_user,
                                         start_date, end_date, filter_supervisor,
                                         page, filter_model, filter_record, filter_type):
        domain = self._build_domain(filter_date, filter_user, start_date,
                                    end_date, filter_supervisor, filter_model,
                                    filter_record, filter_type)
        domain = self._apply_user_group_filter(domain)
        domain += [('sh_state', '=', 'overdue')]
        limit = self.env.company.sh_due_table or 10
        acts = self.env['mail.activity'].with_context(
            active_test=False).search(domain, order='date_deadline asc')
        return self._render_table(
            'sh_activities_management.sh_crm_db_activity_overdue_tbl',
            acts, page, limit, 'overdue')

    @api.model
    def get_sh_crm_activity_cancelled_tbl(self, filter_date, filter_user,
                                           start_date, end_date, filter_supervisor,
                                           page, filter_model, filter_record, filter_type):
        domain = self._build_domain(filter_date, filter_user, start_date,
                                    end_date, filter_supervisor, filter_model,
                                    filter_record, filter_type)
        domain = self._apply_user_group_filter(domain)
        domain += [('sh_state', '=', 'cancel')]
        limit = self.env.company.sh_cancel_table or 10
        acts = self.env['mail.activity'].with_context(
            active_test=False).search(domain, order='date_deadline asc')
        return self._render_table(
            'sh_activities_management.sh_crm_db_activity_cancelled_tbl',
            acts, page, limit, 'cancelled')