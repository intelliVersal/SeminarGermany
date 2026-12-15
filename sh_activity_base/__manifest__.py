# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.
{
    "name": "Activity Base",
    "author": "Softhealer Technologies",
    "website": "https://www.softhealer.com",
    "support": "support@softhealer.com",
    "version": "1.0",
    "category": "Discuss",
    "summary": """ Activity Management Odoo, Activity Scheduler Odoo, Manage Project Activity, Manage Employee Activity Module, Manage Supervisor Activity, Filter Completed Activity,filter planned Activity Odoo """,
    "description": """Do you want to show the activities list beautifully? Do you want to show the well-organized structure of activities?""",
    "depends": [
        'mail'
    ],
    "data": [
        'views/res_config_settings_views.xml',
    ],
    "assets": {
        "web.assets_backend": [
            "sh_activity_base/static/src/js/activity_menu_patch.js",
        ],
    },
    "images": ["static/description/background.png"],
    "license": "OPL-1",
    "installable": True,
    "auto_install": False,
    "application": True,
    "price": "0",
    "currency": "EUR"
}