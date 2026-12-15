# Part of Odoo. See LICENSE file for full copyright and licensing details.

import logging
from odoo import api, fields, models, tools, _, SUPERUSER_ID
_logger = logging.getLogger(__name__)

from odoo import fields, models
class IrMailServer(models.Model):
    _inherit = "ir.mail_server"

    company_id = fields.Many2one("res.company", "Company")


class CompanyInh(models.Model):
    _inherit = 'res.company'

    reply_address = fields.Char(string="Reply To")
class MailImessageinh(models.Model):
    _inherit = 'mail.message'

    company_id = fields.Many2one("res.company", "Company")
    vals = fields.Text("Vals")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals['email_from'] = self.env.company.email 
            vals['reply_to'] = self.env.company.reply_address
            if vals.get("model") and vals.get("res_id"):
                current_object = self.env[vals["model"]].browse(vals["res_id"])
                if hasattr(current_object, "company_id") and current_object.company_id:
                    vals["company_id"] = current_object.company_id.id
                    vals['reply_to'] = current_object.company_id.reply_address
                    vals['email_from'] = current_object.company_id.email
            if not vals.get("company_id"):
                vals["company_id"] = self.env.company.id

            vals["vals"] =vals_list
            # if not vals.get("mail_server_id"):
            #     vals["mail_server_id"] = (self.sudo().env["ir.mail_server"].search([("company_id", "=", vals.get("company_id", False))], order="sequence",limit=1).id)

        return super(MailImessageinh, self).create(vals_list)

class MailInh(models.Model):
    _inherit = 'mail.mail'

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            email_from = self.env.company.email
            reply_to = self.env.company.reply_address
            if vals.get("mail_message_id"):
                email_from = self.env['mail.message'].search([("id",'=',vals["mail_message_id"])]).email_from
                reply_to = self.env['mail.message'].search([("id",'=',vals["mail_message_id"])]).reply_to
            vals['email_from'] = email_from
            vals['reply_to'] = reply_to
        
        _logger.info('## Mail Vals %s', vals_list)
        return super(MailInh, self).create(vals_list)


