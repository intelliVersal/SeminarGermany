{
    'name': "E-Commerce Quotation Request",
    'summary': """E-Commerce Quotation Request""",
    'description': """
        1: Request a quotation from e-commerce
    """,
    'author': "Wabsol",
    'website': "https://www.wabsol.com/",
    "license": "OPL-1",
    'version': '1.0',
    'depends': ['website', 'website_sale', 'payment', 'mail'],
    'data': [
        'data/mail_template_data.xml',
        'views/website_views.xml',
        'views/website_templates.xml',
        'views/phone_optional_template.xml',
    ],
    'application': False,
}
