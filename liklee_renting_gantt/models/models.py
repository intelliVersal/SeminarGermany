# -*- coding: utf-8 -*-

import datetime

from odoo.tools import html2plaintext as text_from_html

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class liklee_renting_gantt(models.Model):
    _name = 'liklee_renting_gantt.note'
    _inherit = ['mail.thread']
    _description = 'Note'
    _check_company_auto = True

    _sql_constraints = [
        ('note_date_company_uniq', 'unique(note_date, company_id)', 'A day may only have one note!'),
    ]

    def _default_note_date(self):
        return self._context.get('add_renting_gantt_note_date') or fields.Date.today()

    company_id = fields.Many2one('res.company', string='Company', required=True, readonly=True,
                                 default=lambda self: self.env.company)
    note_date = fields.Date(default=_default_note_date)
    pickup_date = fields.Datetime("Start Date", compute='_compute_datetime', store=True)
    return_date = fields.Datetime("End Date", compute='_compute_datetime', store=True)
    note = fields.Html(required=True, store=True)
    note_text = fields.Text(compute='_compute_note_text', store=True, tracking=True)

    @api.depends('note_date')
    def _compute_datetime(self):
        day_begin = datetime.time(0, 0, 1)
        day_end = datetime.time(23, 59, 59)
        for rec in self:
            if rec.note_date:
                rec.pickup_date = datetime.datetime.combine(rec.note_date, day_begin)
                rec.return_date = datetime.datetime.combine(rec.note_date, day_end)

    @api.depends('note')
    def _compute_note_text(self):
        for rec in self:
            if rec.note:
                rec.note_text = text_from_html(str(rec.note))
            else:
                rec.note_text = False

    @api.constrains('note')
    def _check_note_not_empty(self):
        for rec in self:
            note_str = str(rec.note).strip() if rec.note else ''
            if not note_str or note_str in ('<p><br></p>', '<p><br/></p>', '<br>', '<br/>'):
                raise ValidationError(_('The note cannot be empty. Please enter a note for this day.'))


# ---------------------------------------------------------------------------
# Local HTML-to-text helpers (fallback if odoo.tools.html_utils is unavailable)
# These were originally adapted from the Odoo website module in Odoo 17 and
# are kept here as a self-contained fallback. If text_from_html imported
# successfully above, none of these functions are called at runtime.
# ---------------------------------------------------------------------------

_PADDED_BLOCK = set('p h1 h2 h3 h4 h5 h6'.split())
# https://developer.mozilla.org/en-US/docs/HTML/Block-level_elements minus p
_MISC_BLOCK = set((
    'address article aside audio blockquote canvas dd dl div figcaption figure'
    ' footer form header hgroup hr ol output pre section tfoot ul video'
).split())


def _collapse_whitespace(text):
    """Collapses sequences of whitespace characters in ``text`` to a single space."""
    return re.sub(r'\s+', ' ', text)


def _realize_padding(it):
    """Fold and convert padding requests: integers in the output sequence are
    requests for at least n newlines of padding. Runs thereof can be collapsed
    into the largest requests and converted to newlines.
    """
    padding = 0
    for item in it:
        if isinstance(item, int):
            padding = max(padding, item)
            continue
        if padding:
            yield '\n' * padding
            padding = 0
        yield item
    # leftover padding irrelevant as the output will be stripped


def _wrap(element, output, wrapper=''):
    """Recursively extracts text from ``element`` (via _element_to_text), and
    wraps it all in ``wrapper``. Extracted text is added to ``output``

    :type wrapper: basestring | int
    """
    output.append(wrapper)
    if element.text:
        output.append(_collapse_whitespace(element.text))
    for child in element:
        _element_to_text(child, output)
    output.append(wrapper)


def _element_to_text(e, output):
    if e.tag == 'br':
        output.append('\n')
    elif e.tag in _PADDED_BLOCK:
        _wrap(e, output, 2)
    elif e.tag in _MISC_BLOCK:
        _wrap(e, output, 1)
    else:
        # inline
        _wrap(e, output)

    if e.tail:
        output.append(_collapse_whitespace(e.tail))
