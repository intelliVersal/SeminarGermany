from odoo import models, fields, api


class ResCompany(models.Model):
    _inherit = 'res.company'
   
    favicon = fields.Binary(string="Favicon")


class SlideChannel(models.Model):
    _inherit = "slide.channel"

    company_id = fields.Many2one('res.company', string="Company")
    headline1 = fields.Char(string="Headline 1", translate=True, default="Training Content")
    headline2 = fields.Char(string="Headline 2", translate=True, default="Legal Basis")
    rechtsgrundlage_content = fields.Text(string="Legal Basis Content", translate=True, default="This document was generated automatically and is valid without a signature.")


class SurveySurvey(models.Model):
    _inherit = "survey.survey"

    auto_skip_certification_prompt = fields.Boolean(
        string="Auto-answer this survey (skip confusing prompt)",
        help="For survey used purely as a formality gate to unlock a course "
             "certificate (e.g. a single 'Do you need a certificate?' "
             "Yes/No question with no real scoring), automatically answer "
             "and submit it in the background as soon as the participant "
             "opens it, instead of making them answer manually. "
             "The certificate itself is still only sent if 'Is a "
             "Certification' is checked and a Certification Email Template "
             "is set below - this option only hides the confusing prompt, "
             "it does not affect certificate delivery.",
    )


class SurveyUserInput(models.Model):
    _inherit = "survey.user_input"

    certification_number = fields.Char(
        string="Certification Number",
        copy=False,
        readonly=True,
        index=True,
        help="Unique sequential number assigned to this certificate the first time it is earned.",
    )

    def write(self, vals):
        res = super().write(vals)
        # Assign the certificate number once, the first time a user_input qualifies
        # as a passed certification. Never reassigned afterwards, so numbers stay
        # sequential and stable even if the record is written to again later.
        to_number = self.filtered(
            lambda ui: ui.survey_id.certification
            and ui.scoring_success
            and not ui.certification_number
        )
        for user_input in to_number:
            user_input.certification_number = self.env['ir.sequence'].next_by_code(
                'survey.user_input.certification'
            )
        return res
