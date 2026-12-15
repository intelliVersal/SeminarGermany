# See LICENSE file for full copyright and licensing details.

{
    # Module information
    "name": "Product Image for Sale",
    "version": "17.0",
    "category": "Sales Management",
    "sequence": "1",
    "summary": """Product Image for Quotation/Sale Reports.""",
    "description": """Product Image for Quotation/Sale Reports.""",
    "license": "LGPL-3",
    # Author
    "author": "HAK Technologies",
    "website": "http://www.HAKTechnologies.com",
    "maintainer": "HAKTechnologies",
    # Dependencies
    "depends": ["sale_management"],
    # Views
    "data": ["views/sale_product_view.xml", "views/report_saleorder.xml"],
    # Techical
    "installable": True,
    "auto_install": False,
}
