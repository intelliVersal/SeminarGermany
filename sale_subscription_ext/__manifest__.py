# -*- coding: utf-8 -*-
{
    'name': "Subscription Extension",
    'summary': 'Customization related to Subscriptions',
    'description': """
        1: Different Email template for sales order after purchasing subscription online
    """,
    'author': "Wabsol",
    'website': "https://www.wabsol.com/",
    "license": "OPL-1",
    'version': '0.1',
    'category': 'Hidden',

    'depends': ['sale_subscription', 'website_sale_subscription'],
    'data': [
        'views/res_config_settings_views.xml',
        'views/sale_subscription_views.xml',
        'views/sale_portal_templates.xml',
        'data/mail_template_data.xml',
    ],

    'installable': True,
}
