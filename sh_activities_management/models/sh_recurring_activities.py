# -*- coding: utf-8 -*-
# Copyright (C) Softhealer Technologies.
from odoo import fields, models, api
from dateutil import rrule
from datetime import timedelta
import datetime
import calendar
from dateutil.relativedelta import relativedelta
from datetime import time

HOURS_PER_DAY = 24

def float_to_time(float_hour):
    hours = int(float_hour)
    minutes = int(round((float_hour - hours) * 60))
    return time(hours, minutes)

RRULE_WEEKDAY_TO_FIELD = {
    rrule.MO.weekday: 'mo',
    rrule.TU.weekday: 'tu',
    rrule.WE.weekday: 'we',
    rrule.TH.weekday: 'th',
    rrule.FR.weekday: 'fr',
    rrule.SA.weekday: 'sa',
    rrule.SU.weekday: 'su',
}

RRULE_TYPE_SELECTION = [
    ('daily', 'Days'),
    ('weekly', 'Weeks'),
    ('monthly', 'Months'),
    ('yearly', 'Years'),
]

END_TYPE_SELECTION = [
    ('count', 'Number of repetitions'),
    ('end_date', 'End date'),
]

MONTH_BY_SELECTION = [
    ('date', 'Date of month'),
    ('day', 'Day of month'),
]

WEEKDAY_SELECTION = [
    ('SU', 'Sunday'),
    ('MO', 'Monday'),
    ('TU', 'Tuesday'),
    ('WE', 'Wednesday'),
    ('TH', 'Thursday'),
    ('FR', 'Friday'),
    ('SA', 'Saturday'),
]

BYDAY_SELECTION = [
    ('1', 'First'),
    ('2', 'Second'),
    ('3', 'Third'),
    ('4', 'Fourth'),
    ('-1', 'Last'),
]


class RecurringActivities(models.Model):
    _name = 'sh.recurring.activities'
    _description = 'Helps to keep manage the recurrent Events'
    _rec_name = 'reference'

    reference = fields.Reference(string='Related Document',
                                 selection='_reference_models',required="1")
    start_after_days = fields.Integer("Starts From")
    recurrency = fields.Boolean('Recurrent', help="Recurrent Activity")
    interval = fields.Integer(
        string='Repeat Every', readonly=False,
        help="Repeat every (Days/Week/Month/Year)",default="1")
    rrule_type = fields.Selection(RRULE_TYPE_SELECTION, string='Recurrence',
                                  help="Let the Activity automatically repeat at that interval",
                                  readonly=False)
    mo = fields.Boolean('Mon', readonly=False)
    tu = fields.Boolean('Tue', readonly=False)
    we = fields.Boolean('Wed', readonly=False)
    th = fields.Boolean('Thu', readonly=False)
    fr = fields.Boolean('Fri', readonly=False)
    sa = fields.Boolean('Sat', readonly=False)
    su = fields.Boolean('Sun', readonly=False)
    month_by = fields.Selection(
        MONTH_BY_SELECTION, string='Option', readonly=False)
    day = fields.Integer(
        'Date of month', readonly=False, help="Day of Month",default='1')
    byday = fields.Selection(
        BYDAY_SELECTION, readonly=False)
    weekday = fields.Selection(
        WEEKDAY_SELECTION, readonly=False)
    month_year = fields.Selection(
        [('Jan', 'January'), ('Feb', 'February'), ('Mar', 'March'), ('Apr', 'April'), ('May', 'May'), ('Jun', 'June'), ('Jul', 'July'), ('Aug', 'August'), ('Sep', 'September'), ('Oct', 'October'), ('Nov', 'November'), ('Dec', 'December')], default='Jan')
    end_type = fields.Selection(
        END_TYPE_SELECTION, string='Recurrence Termination',readonly=False)
    count = fields.Integer(
        string='Repeat', help="Repeat x times", readonly=False)
    until = fields.Date(readonly=False)
    activity_id = fields.Many2one('mail.activity.type')
    user_id = fields.Many2one('res.users', string='Assigned to')
    summary = fields.Char("Summary")
    description = fields.Html("Note")
    mail_activities = fields.Many2many('mail.activity')

    sh_activity_tags = fields.Many2many('sh.activity.tags', string="Activity Tags")
    supervisor_id = fields.Many2one('res.users', string="Supervisor")
    sh_user_ids = fields.Many2many('res.users', string="Assign Multi User")
    sh_time_deadline = fields.Float('Remainder Time')
    sh_activity_alarm_ids = fields.Many2many('sh.activity.alarm', string="Remainders")
