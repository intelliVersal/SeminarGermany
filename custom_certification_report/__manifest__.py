# -*- coding: utf-8 -*-
{
    'name': "Custom Survey Certificate",
    'summary': 'Custom Survey Certificate',
    'description': """
        Also includes:
        1) Two fixes for the fullscreen eLearning player showing a blank
           content area (see static/src/js/fullscreen_quiz_click_fix.js).
        2) An optional "Auto-answer this survey" checkbox on survey.survey
           (Options tab, next to Certification Email Template). For a
           survey used purely as a formality gate to unlock a course
           certificate (e.g. a single 'Do you need a certificate?' Yes/No
           question with no real scoring), this silently answers and
           submits it in the background the moment the participant opens
           it, instead of showing them a confusing question. Certificate
           delivery itself still relies on core Odoo: check "Is a
           Certification" and set a "Certification Email Template" on the
           survey and Odoo will e-mail the certificate (using our custom
           branded report) automatically as soon as the participant passes.
           See static/src/js/survey_auto_skip_certification.js.
    """,
    'author': "Wabsol",
    'website': "https://www.wabsol.com/",
    "license": "OPL-1",
    'version': '1.0',
    'category': 'Hidden',

    'depends': ['survey', 'website_slides_survey', 'website_slides'],
    'data': [
        'data/ir_sequence_data.xml',
        'reports/certification_templates.xml',
        'views/views.xml',
        'views/survey_auto_skip_templates.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'custom_certification_report/static/src/js/fullscreen_quiz_click_fix.js',
            'custom_certification_report/static/src/js/survey_auto_skip_certification.js',
        ],
    },

    'installable': True,
    'post_init_hook': 'post_init_hook',
}
