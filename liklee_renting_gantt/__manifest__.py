# -*- coding: utf-8 -*-
{
    'name': "Renting Gantt Note",
    'summary': "Renting Gantt with Note",
    'description': "Renting Gantt with Note",
    'author': "Lik @Fiverr",
    "license": "AGPL-3",
    'category': 'Sales/Sales',
    'version': '1.0',
    'depends': ['base', 'web', 'mail', 'web_gantt', 'sale_renting'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
    ],
    'assets': {
        'web.assets_backend_lazy': [
            'liklee_renting_gantt/static/src/js/renting_gantt_model.js',
            'liklee_renting_gantt/static/src/js/renting_gantt_renderer.js',
            'liklee_renting_gantt/static/src/js/renting_gantt_view.js',
            'liklee_renting_gantt/static/src/xml/renting_gantt.xml',
            'liklee_renting_gantt/static/src/scss/renting_gantt.scss',
        ],
    },
    'post_init_hook': 'post_init_hook',
    'uninstall_hook': 'uninstall_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
    'sequence': 1000,
}