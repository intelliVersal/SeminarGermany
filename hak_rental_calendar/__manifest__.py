# -*- coding: utf-8 -*-
{
    'name': "Rental ext",
    'summary': "Rental Calendar Extension",
    'description': """
Long description of module's purpose
    """,
    'author': "HAK Technologies",
    'website': "https://www.HAKTechnologies.com",
    'category': 'Uncategorized',
    'version': '1.0',
    "license": "AGPL-3",
    'depends': ['base', 'sale_renting', 'web_gantt'],
    'data': [
        # 'security/ir.model.access.csv',   # commented out: no custom model defined in this module
        'views/views.xml',
        # 'views/templates.xml',            # commented out: no active templates used
    ],
}
