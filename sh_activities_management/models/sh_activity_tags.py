# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.

from odoo import fields, models
from random import randint


class ActivityTags(models.Model):
    _name = 'sh.activity.tags'
    _description = "Activity Tags"

    def _get_default_color(self):
        return randint(1, 11)

    name = fields.Char('Tag Name', required=True, translate=True)
    color = fields.Integer('Color')
