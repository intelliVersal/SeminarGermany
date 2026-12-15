# -*- coding: utf-8 -*-
{
    'name': "Sell Multiple Courses registrations",
    'summary': 'Register courses for multiple members',
    'description': """
        1: Be able to register Multiple course
        2: Phone number shouldn't be required
        3: Add registration(web/signup) button on checkout
    """,
    'author': "Wabsol",
    'website': "https://www.wabsol.com/",
    "license": "OPL-1",
    'version': '1.0',
    'category': 'Hidden',

    'depends': ['website_sale_slides', 'sale', 'website_slides'],
    'data': [
        'views/sale_order_views.xml',
        'views/website_sale_templates.xml',
        'views/website_slides_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            # 'website_multi_sale_slides/static/src/js/website_sale.js',
            'website_multi_sale_slides/static/src/js/slides_course_join.js',
        ],
    },

    'installable': True,
}
