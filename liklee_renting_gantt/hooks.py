# -*- coding: utf-8 -*-
import logging
from lxml import etree

_logger = logging.getLogger(__name__)

_INHERIT_VIEW_NAME = 'sale.order.line.gantt.schedule.renting.inherit'


def post_init_hook(env):
    gantt_view = env.ref('sale_renting.sale_order_line_gantt_schedule', raise_if_not_found=False)
    if not gantt_view:
        _logger.warning('[liklee_renting_gantt] Could not find sale_renting.sale_order_line_gantt_schedule')
        return

    existing = env['ir.ui.view'].search([
        ('inherit_id', '=', gantt_view.id),
        ('name', '=', _INHERIT_VIEW_NAME),
    ])
    if existing:
        _logger.info('[liklee_renting_gantt] Inherit view already exists, skipping.')
        return

    arch = '''<data>
        <xpath expr="//gantt" position="attributes">
            <attribute name="js_class">renting_gantt</attribute>
        </xpath>
    </data>'''

    env['ir.ui.view'].create({
        'name': _INHERIT_VIEW_NAME,
        'model': 'sale.order.line',
        'inherit_id': gantt_view.id,
        'arch_base': arch,
    })
    _logger.info('[liklee_renting_gantt] Successfully patched gantt view with js_class=renting_gantt')


def uninstall_hook(env):
    env['ir.ui.view'].search([
        ('name', '=', _INHERIT_VIEW_NAME),
    ]).unlink()
    _logger.info('[liklee_renting_gantt] Removed renting_gantt js_class patch')