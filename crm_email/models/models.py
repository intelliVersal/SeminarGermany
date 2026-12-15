# -*- coding: utf-8 -*-

from odoo import models, fields, api
class CrmTeamInh(models.Model):
    _inherit = 'crm.team.member'
    _check_company_auto = False


    crm_team_id = fields.Many2one(
    'crm.team', string='Sales Team', group_expand='_read_group_crm_team_id',
    default=False,  # TDE: temporary fix to activate depending computed fields
    check_company=False, index=True, ondelete="cascade", required=True)


class CrmTeam(models.Model):
    _inherit = "crm.team"
    _check_company_auto = False

    member_ids = fields.Many2many(
        'res.users', string='Salespersons',
        domain="[('share', '=', False)]",
        compute='_compute_member_ids', inverse='_inverse_member_ids', search='_search_member_ids',
        help="Users assigned to this team.")
    
    
    def write(self, values):
        res = super(CrmTeam, self).write(values)

        if values.get('member_ids'):
            self._add_members_to_favorites()
        return res


class ServerInh(models.Model):
    _inherit = 'fetchmail.server'

    company_id = fields.Many2one('res.company')


class CRMLeadInh(models.Model):
    _inherit = 'crm.lead'

    @api.model
    def message_new(self, msg_dict, custom_values=None):
        """ Overrides mail_thread message_new that is called by the mailgateway
            through message_process.
            This override updates the document according to the email.
        """
        self = self.with_context(default_user_id=False)

        if custom_values is None:
            custom_values = {}
        defaults = {}
        if 'default_fetchmail_server_id' in self.env.context:
            server = self.env['fetchmail.server'].browse([self.env.context['default_fetchmail_server_id']])
            team_id=self.env['crm.team'].search([('company_id', '=', server[0].company_id.id)], limit = 1)
            if server:
                defaults = {
                    'company_id': server[0].company_id.id,
                    'team_id':team_id.id
                }
        defaults.update(custom_values)
        return super(CRMLeadInh, self).message_new(msg_dict, custom_values=defaults)
