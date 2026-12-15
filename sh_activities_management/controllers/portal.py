# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.

from collections import OrderedDict
from dateutil.relativedelta import relativedelta
from operator import itemgetter
from odoo import fields, http, _
from odoo.http import request
from odoo.tools import date_utils, groupby as groupbyelem
from odoo.osv.expression import AND
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
import json
import datetime
from odoo.tools import DEFAULT_SERVER_DATE_FORMAT
from datetime import datetime, date, timedelta, time

import base64

HOURS_PER_DAY = 24


def float_to_time(float_hour):
    hours = int(float_hour)
    minutes = int(round((float_hour - hours) * 60))
    return time(hours, minutes)


class ShActivityPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        activity_obj = request.env['mail.activity']
        activity_count = activity_obj.sudo().search_count(
            [('user_id', '=', request.env.user.id)])
        values['activity_count'] = activity_count if activity_count else '0'
        return values

    @http.route(['/my/activities', '/my/activities/page/<int:page>'],
                type='http', auth="user", website=True)
    def portal_my_activities(self, page=1, sortby=None, filterby=None,
                              search=None, search_in='all', groupby=None, **kw):
        Activity_sudo = request.env['mail.activity'].sudo()
        values = self._prepare_portal_layout_values()
        rec_user_id = request.env['mail.activity'].sudo().search(
            [('user_id', '=', request.env.user.id)], limit=1)

        searchbar_sortings = {
            'date': {'label': _('Newest'), 'order': 'date_deadline desc', 'sequence': 1},
            'name': {'label': _('Name'), 'order': 'res_name', 'sequence': 2},
        }

        searchbar_inputs = {
            'all': {'input': 'all', 'label': _('Search in All')},
            'name': {'input': 'res_name', 'label': _('Search in Name')},
        }

        searchbar_groupby = {
            'none': {'input': 'none', 'label': _('None')},
            'activity_type': {'input': 'activity_type', 'label': _('Type')},
            'user': {'input': 'user', 'label': _('Assigned to')},
        }

        today = fields.Date.today()
        quarter_start, quarter_end = date_utils.get_quarter(today)
        last_week = today + relativedelta(weeks=-1)
        last_month = today + relativedelta(months=-1)
        last_year = today + relativedelta(years=-1)

        searchbar_filters = {
            'all': {'label': _('All'), 'domain': []},
            'today': {'label': _('Today'), 'domain': [("date_deadline", "=", today)]},
            'week': {'label': _('This week'), 'domain': [
                ('date_deadline', '>=', date_utils.start_of(today, "week")),
                ('date_deadline', '<=', date_utils.end_of(today, 'week'))]},
            'month': {'label': _('This month'), 'domain': [
                ('date_deadline', '>=', date_utils.start_of(today, 'month')),
                ('date_deadline', '<=', date_utils.end_of(today, 'month'))]},
            'year': {'label': _('This year'), 'domain': [
                ('date_deadline', '>=', date_utils.start_of(today, 'year')),
                ('date_deadline', '<=', date_utils.end_of(today, 'year'))]},
            'quarter': {'label': _('This Quarter'), 'domain': [
                ('date_deadline', '>=', quarter_start),
                ('date_deadline', '<=', quarter_end)]},
            'last_week': {'label': _('Last week'), 'domain': [
                ('date_deadline', '>=', date_utils.start_of(last_week, "week")),
                ('date_deadline', '<=', date_utils.end_of(last_week, 'week'))]},
            'last_month': {'label': _('Last month'), 'domain': [
                ('date_deadline', '>=', date_utils.start_of(last_month, 'month')),
                ('date_deadline', '<=', date_utils.end_of(last_month, 'month'))]},
            'last_year': {'label': _('Last year'), 'domain': [
                ('date_deadline', '>=', date_utils.start_of(last_year, 'year')),
                ('date_deadline', '<=', date_utils.end_of(last_year, 'year'))]},
        }

        if not sortby:
            sortby = 'date'
        order = searchbar_sortings[sortby]['order']

        if not filterby:
            filterby = 'all'
        domain = AND([searchbar_filters[filterby]['domain']])

        if search and search_in:
            domain = AND([domain, [('res_name', 'ilike', search)]])
        domain = AND([domain, [('user_id', '=', rec_user_id.user_id.id)]])

        if not groupby:
            groupby = 'none'

        activity_count = Activity_sudo.search_count(domain)

        pager = portal_pager(
            url="/my/activities",
            url_args={'sortby': sortby, 'search_in': search_in,
                      'search': search, 'filterby': filterby, 'groupby': groupby},
            total=activity_count,
            page=page,
            step=self._items_per_page
        )

        activity = Activity_sudo.search(
            domain, order=order, limit=self._items_per_page, offset=pager['offset'])

        groupby_mapping = {
            'activity_type': 'activity_type_id',
            'user': 'user_id',
        }

        group = groupby_mapping.get(groupby)
        if group:
            grouped_activity = [Activity_sudo.concat(
                *g) for k, g in groupbyelem(activity, itemgetter(group))]
        else:
            grouped_activity = [activity]
            grouped_activity[0] = grouped_activity[0].sorted(
                lambda a: a)

        values.update({
            'activity': activity,
            'grouped_activity': grouped_activity,
            'page_name': 'sh_activity',
            'default_url': '/my/activities',
            'activity_count': activity_count,
            'pager': pager,
            'searchbar_sortings': searchbar_sortings,
            'search_in': search_in,
            'sortby': sortby,
            'groupby': groupby,
            'searchbar_inputs': searchbar_inputs,
            'searchbar_groupby': searchbar_groupby,
            'searchbar_filters': OrderedDict(sorted(searchbar_filters.items())),
            'filterby': filterby,
        })
        return request.render("sh_activities_management.portal_my_activities", values)

    @http.route('/my/activities/<int:activity_id>', type='http', auth="public", website=True)
    def portal_my_activity_form(self, activity_id, **kw):
        Activity_sudo = request.env['mail.activity'].sudo().search(
            [('user_id', '=', request.env.user.id), ('id', '=', activity_id)], limit=1)
        model_obj = request.env['ir.model'].sudo().search_read([], ['name', 'id'])
        values = {
            'sh_activity': Activity_sudo,
            'model_obj': model_obj,
            'current_res_id': Activity_sudo.res_id
        }
        return request.render('sh_activities_management.portal_activity_form_template', values)

    @http.route('/done-activity', type='http', auth="public", methods=["POST"],
                website=True, csrf=False)
    def done_activity(self, **post):
        dic = {}
        if post.get('feedback'):
            activity_id = request.env['mail.activity'].sudo().search(
                [('id', '=', int(post.get('id')))], limit=1)
            if activity_id:
                obj = activity_id._action_done(
                    feedback=post.get('feedback'), attachment_ids=None)
                dic.update({'success': 'Done'})
        else:
            dic.update({'error': 'FeedBack is required'})
        return json.dumps(dic)

    @http.route('/relt_document_onchange', type='json', auth="user")
    def relt_document_onchange(self, **kw):
        Model = request.env['ir.model'].sudo().search(
            [('id', '=', kw['search_id'])]).exists() if kw['search_id'] else False
        all_dic = {}
        if Model:
            record = request.env[Model.model].sudo().search([])
            for rec in record:
                all_dic.update({str(rec.id) + 'rec_id': rec.name})
        return json.dumps(all_dic)

    @http.route('/get_relateddocumentdata', type='json', auth="user")
    def get_relateddocumentdata(self, dialog_search_id):
        dialog_search_id = dialog_search_id.replace('doc', '')
        Model = request.env['ir.model'].sudo().search(
            [('id', '=', dialog_search_id)]).exists() if dialog_search_id else False
        all_dic = {}
        if Model:
            record = request.env[Model.model].sudo().search([])
            for rec in record:
                all_dic.update({str(rec.id) + 'doc_id': rec.name})
        return json.dumps(all_dic)

    def _build_activity_vals(self, kw):
        """Build vals dict from portal form POST data."""
        vals = {}
        if kw.get('due_date'):
            vals['date_deadline'] = datetime.strptime(
                kw['due_date'], DEFAULT_SERVER_DATE_FORMAT).date()
            if kw.get('duedatereminder'):
                vals['sh_date_deadline'] = datetime.strptime(
                    kw['due_date'], DEFAULT_SERVER_DATE_FORMAT)
        if kw.get('link_activity_type_id'):
            vals['activity_type_id'] = int(kw['link_activity_type_id'])
        if kw.get('assigned_to'):
            vals['user_id'] = int(kw['assigned_to'])
        if kw.get('supervisor'):
            vals['supervisor_id'] = int(kw['supervisor'])
        if kw.get('summary'):
            vals['summary'] = kw['summary']
        if kw.get('activity_tags'):
            vals['sh_activity_tags'] = kw['activity_tags']
        if kw.get('reminders'):
            vals['sh_activity_alarm_ids'] = kw['reminders']
        if kw.get('user_ids'):
            vals['sh_user_ids'] = kw['user_ids']
        if kw.get('rel_doc_name'):
            vals['res_model_id'] = int(kw['rel_doc_name'])
        if kw.get('doc_name') and kw.get('relt_doc_data'):
            res_model = request.env['ir.model'].sudo().search(
                [('id', '=', int(kw['rel_doc_name']))])
            rec_id = kw['relt_doc_data'].replace("rec_id", "")
            vals.update({
                'res_name': kw['doc_name'],
                'res_id': int(rec_id),
                'reference': '%s,%s' % (res_model.model, rec_id),
            })
        return vals

    @http.route('/create_activity_next', type='http', auth="public",
                methods=["POST"], website=True, csrf=False)
    def create_next_activity(self, **kw):
        dic = {}
        vals = self._build_activity_vals(kw)
        if vals:
            result = request.env['mail.activity'].sudo().create(vals)
            dic['success' if result else 'error'] = 'success' if result else 'error'
        return json.dumps(dic)

    @http.route('/create_activity', type='http', auth="public",
                methods=["POST"], website=True, csrf=False)
    def create_activity(self, **kw):
        dic = {}
        vals = self._build_activity_vals(kw)
        if vals:
            result = request.env['mail.activity'].sudo().create(vals)
            dic['success' if result else 'error'] = 'success' if result else 'error'
        return json.dumps(dic)

    @http.route('/cancel-activity', type='http', auth="user",
                website=True, csrf=False)
    def cancel_activity(self, **kw):
        dic = {}
        if kw.get('id'):
            activity_id = request.env['mail.activity'].sudo().browse(int(kw['id']))
            if activity_id:
                activity_id.action_cancel()
                dic['success'] = 'success'
            else:
                dic['error'] = 'error'
        return json.dumps(dic)

    @http.route('/done_schedule_next_activity', type='http', auth="user",
                website=True, csrf=False)
    def done_schedule_next(self, **kw):
        dic = {}
        if kw.get('id'):
            activity_id = request.env['mail.activity'].sudo().browse(int(kw['id']))
            if activity_id:
                messages, next_activities = activity_id._action_done(feedback=False)
                dic['error' if next_activities else 'success'] = (
                    'error' if next_activities else 'success')
        return json.dumps(dic)

    @http.route('/save_record_action', type='http', auth="user",
                website=True, csrf=False)
    def save_record_action(self, **kw):
        dic = {}
        if kw.get('id'):
            activity_id = request.env['mail.activity'].sudo().browse(int(kw['id']))
            if activity_id:
                vals = {}
                if kw.get('due_date'):
                    vals['date_deadline'] = datetime.strptime(
                        kw['due_date'], DEFAULT_SERVER_DATE_FORMAT).date()
                if kw.get('duedatereminder'):
                    vals['sh_date_deadline'] = datetime.strptime(
                        kw['due_date'], DEFAULT_SERVER_DATE_FORMAT)
                if kw.get('link_activity_type_id'):
                    vals['activity_type_id'] = int(kw['link_activity_type_id'])
                if kw.get('assigned_to'):
                    vals['user_id'] = int(kw['assigned_to'])
                if kw.get('supervisor'):
                    vals['supervisor_id'] = int(kw['supervisor'])
                if kw.get('summary'):
                    vals['summary'] = kw['summary']
                if kw.get('activity_tags'):
                    vals['sh_activity_tags'] = kw['activity_tags']
                if kw.get('reminders'):
                    vals['sh_activity_alarm_ids'] = kw['reminders']
                if kw.get('user_ids'):
                    vals['sh_user_ids'] = kw['user_ids']
                if vals:
                    result = activity_id.write(vals)
                    dic['success' if result else 'error'] = 'success' if result else 'error'
        return json.dumps(dic)