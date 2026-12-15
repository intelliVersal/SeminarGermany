# -*- coding: utf-8 -*-
{
    'name': "Rental ext",

    'summary': """
        Rental module customizations""",

    'description': """
        Rental module customizations:
    """,

    'author': "HAK Technologies",
    'website': "http://www.HAKTechnologies.com",
    'images': ['static/description/banner.png'],
    'license': 'AGPL-3',
    'category': 'rental',
    'version': '1.0',

    # sale_renting: Odoo 19 Enterprise Rental module
    # web_gantt:    Still required for Gantt view (Enterprise only)
    'depends': ['base', 'sale_renting', 'web'],

    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            # 'rental_calender/static/src/xml/rental_gantt.xml',
            'rental_calender/static/src/css/main.css',
            'rental_calender/static/src/views/sale_calendar/sale_calendar_model.js',
            'rental_calender/static/src/views/sale_calendar/sale_calendar_controller.js',
            'rental_calender/static/src/views/sale_calendar/calendar_button.xml',
        ],
    },
}
