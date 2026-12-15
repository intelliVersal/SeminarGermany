{
    'name': 'IVIS Web Form',
    "author": "IVIS",
    "website": "https://www.intelliVersal.com",
    "support": "info@intelliVersal.com",
    'category': 'Extra Tools',
    "summary": "IVIS Web Form",
    "description": """IVIS Web Form""",
    "version": "17.0",
    "application": True,
    'depends': ['crm', 'product', 'website'],
    'data': [],
    "assets": {
        'web.assets_frontend_lazy': [
            'ivis_web_form/static/src/js/000.js',
        ],
        'web.assets_frontend': [
            'ivis_web_form/static/src/js/form_page_url.js',
        ],
    },
    "images": [],
    "price": 4000000,
    "currency": "EUR",
    "license": "OPL-1",
    "auto_install": False,
    "installable": True,
}
