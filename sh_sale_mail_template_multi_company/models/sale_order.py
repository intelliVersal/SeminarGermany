# -*- coding: utf-8 -*-
# Part of Softhealer Technologies.

from odoo import models,api,_

class SaleOrder(models.Model):

    _inherit = "sale.order"

    def _find_mail_template(self, force_confirmation_template=False):
        self.ensure_one()
        template_id = False

        sale_order_id=self.env['ir.model'].sudo().search([('model','=','sale.order')])

        if self.state in ['draft','sent']:
            mail_template=self.env['mail.template'].search([('template_type','=','quotation'),('company_id','=',self.company_id.id),('model_id','=',sale_order_id.id)], limit=1)
            if mail_template:
                template_id=mail_template

        elif self.state in ['sale','done']:
            mail_template=self.env['mail.template'].search([('template_type','=','confirm'),('company_id','=',self.company_id.id),('model_id','=',sale_order_id.id)], limit=1)
            if mail_template:
                template_id=mail_template

        if not template_id:
            mail_template=self.env['mail.template'].search([('company_id','=',self.company_id.id),('model_id','=',sale_order_id.id)], limit=1)
            if mail_template:
                template_id=mail_template
        return template_id

    def action_cancel(self):

        # =========== Standard Method ========================

        """ Cancel SO after showing the cancel wizard when needed. (cfr :meth:`_show_cancel_wizard`)

        For post-cancel operations, please only override :meth:`_action_cancel`.

        note: self.ensure_one() if the wizard is shown.
        """
        sale_order_id=self.env['ir.model'].sudo().search([('model','=','sale.order')])
        cancel_warning = self._show_cancel_wizard()
        if cancel_warning:
            self.ensure_one()
            template_id=False
            mail_template=self.env['mail.template'].search([('template_type','=','cancel'),('company_id','=',self.company_id.id),('model_id','=',sale_order_id.id)], limit=1)
            if mail_template:
                template_id=mail_template

            if not template_id:
                mail_template=self.env['mail.template'].search([('company_id','=',self.company_id.id),('model_id','=',sale_order_id.id)], limit=1)
                if mail_template:
                    template_id=mail_template

            lang = self.env.context.get('lang')
            # template = self.env['mail.template'].browse(template_id)
            if template_id.lang:
                lang = template_id._render_lang(self.ids)[self.id]
            ctx = {
                'default_use_template': bool(template_id.id),
                'default_template_id': template_id.id,
                'default_order_id': self.id,
                'mark_so_as_canceled': True,
                'default_email_layout_xmlid': "mail.mail_notification_layout_with_responsible_signature",
                'model_description': self.with_context(lang=lang).type_name,
            }
            return {
                'name': _('Cancel %s', self.type_name),
                'view_mode': 'form',
                'res_model': 'sale.order.cancel',
                'view_id': self.env.ref('sale.sale_order_cancel_view_form').id,
                'type': 'ir.actions.act_window',
                'context': ctx,
                'target': 'new'
            }
        else:
            return self._action_cancel()
