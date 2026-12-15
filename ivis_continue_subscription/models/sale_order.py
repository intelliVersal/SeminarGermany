from dateutil.relativedelta import relativedelta
from odoo import models, fields, api


class SaleOrderInherit(models.Model):
    _inherit = 'sale.order'

    # def _handle_subscription_payment_failure(self, invoice, transaction):
    #     res = super(SaleOrderInherit, self)._handle_subscription_payment_failure(invoice, transaction)
    #     if self.next_invoice_date == datetime.today().date():
    #         self.activity_schedule(
    #             'mail.mail_activity_data_todo',
    #             summary=_('Payment Failed - Follow Up Required'),
    #             note=_('The payment for this invoice has failed. Please follow up with the customer.'),
    #             user_id=self.user_id.id,
    #         )
    #     return res

    subscription_state = fields.Selection(
        selection_add=[
            ('8_payment_failure', 'Payment Failure'),
        ],
        ondelete={
            '8_payment_failure': 'set null',
        }
    )

    @api.depends('is_subscription')
    def _compute_subscription_state(self):
        for order in self:
            if order.state not in ['draft', 'sent']:
                continue
            elif order.subscription_state in [
                '2_renewal',
                '7_upsell',
                '8_payment_failure',
            ]:
                continue
            elif order.is_subscription:
                order.subscription_state = (
                    '2_renewal' if order.subscription_id else '1_draft'
                )
            else:
                order.subscription_state = False

    def _handle_subscription_payment_failure(self, invoice, transaction):
        current_date = fields.Date.today()

        # Identify subscriptions that have not reached the auto-close limit
        payment_failure_orders = self.filtered(
            lambda order: current_date < (
                    order.next_invoice_date + relativedelta(
                days=order.plan_id.auto_close_limit or 15
            )
            )
        )

        # Execute standard Odoo payment failure handling
        result = super()._handle_subscription_payment_failure(
            invoice, transaction
        )

        # Mark subscriptions as Payment Failure instead of In Progress
        payment_failure_orders.write({
            'subscription_state': '8_payment_failure',
        })

        return result

    def _group_expand_states(self, states, domain):
        all_states = set(states).union({
            '3_progress',
            '4_paused',
            '8_payment_failure',
            '6_churn',
        })

        state_order = [
            '1_draft',
            '3_progress',
            '4_paused',
            '8_payment_failure',
            '6_churn',
        ]

        return (
                [state for state in state_order if state in all_states]
                + sorted(all_states - set(state_order))
        )