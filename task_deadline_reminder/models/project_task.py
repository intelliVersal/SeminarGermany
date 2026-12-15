# -*- coding: utf-8 -*-
#############################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#
#    Copyright (C) 2025-TODAY Cybrosys Technologies(<https://www.cybrosys.com>)
#    Author: Unnimaya C O(<https://www.cybrosys.com>)
#    You can modify it under the terms of the GNU AFFERO
#    GENERAL PUBLIC LICENSE (AGPL v3) Version 3.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU AFFERO GENERAL PUBLIC LICENSE (AGPL v3) for more details.
#
#    You should have received a copy of the GNU AFFERO GENERAL PUBLIC LICENSE
#    (AGPL v3) along with this program.
#    If not, see <http://www.gnu.org/licenses/>.
#
#############################################################################
from odoo import api, fields, models


class ProjectTask(models.Model):
    """Inherited to add deadline reminder field."""
    _inherit = "project.task"

    is_task_reminder = fields.Boolean(
        string="Reminder",
        help='Task deadline reminder',
    )

    @api.model
    def _cron_deadline_reminder(self):
        """Scheduled action: sends a reminder email to all assignees of tasks
        whose deadline is today and have the reminder flag enabled."""
        today = fields.Date.today()
        tasks = self.search([
            ('date_deadline', '=', today),
            ('is_task_reminder', '=', True),
            ('user_ids', '!=', False),
        ])
        template = self.env.ref(
            'task_deadline_reminder.email_template_deadline_reminder',
            raise_if_not_found=False,
        )
        if not template:
            return True
        for task in tasks:
            emails = [user.email for user in task.user_ids if user.email]
            if not emails:
                continue
            email_values = {
                'email_to': ', '.join(emails),
                'email_cc': False,
                'scheduled_date': False,
                'recipient_ids': [],
                'partner_ids': [],
                'auto_delete': True,
            }
            template.send_mail(task.id, force_send=True,
                               email_values=email_values)
        return True
