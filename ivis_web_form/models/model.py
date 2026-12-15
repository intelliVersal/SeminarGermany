from odoo import api, models, _
from odoo.http import request
import ast
from odoo.exceptions import ValidationError

class ProductProductInherit(models.Model):
    _inherit = "product.product"

    @api.model
    def get_price_by_id(self, id, currency):
        product = self.search([('id', '=', id)], limit=1)
        
        if product:
            return f"{format(product.list_price, '.2f')} {currency.symbol or currency.name}"
        else:
            return 0.0
    
    @api.model
    def get_product_ids(self, product_dict):
        """
        Returns a list of products that match the given domain.

        :param dict product_dict: {<field_name>: <domain>}
        :return: {<field_name>: [[id, name, list_price], ...]}
        :rtype: dict
        """
        try: currency = request.env.user.currency_id 
        except: currency = ''

        for product_field_name, domain in product_dict.items():
            result = self.env["product.product"].search(ast.literal_eval(domain))
            product_list = []

            for product in result:
                formatted_list_price = self.get_price_by_id(product.id, currency)
                product_list.append([product.id, product.name, formatted_list_price])
            
            product_dict[product_field_name] = product_list
        
        return product_dict
        

class CRMLeadInherit(models.Model):
    _inherit = "crm.lead"

    @api.model
    def create_automatic_quotations(self, records):
            
        for rec in records:
            action = rec.action_sale_quotations_new()

            defaults = action.get("context", {})

            field_vals = {
                key.replace('default_', ''): val
                for key, val in defaults.items()
                if key.startswith('default_')
            }
            
            sections = {}

            # Catering
            for product, quantity in [
                (rec.x_studio_drinks_id, rec.x_studio_drinks_quantity),
                (rec.x_studio_breakfast_id, rec.x_studio_breakfast_quantity),
                (rec.x_studio_sandwiches_id, rec.x_studio_sandwiches_quantity),
                (rec.x_studio_lunch_id, rec.x_studio_lunch_quantity),
                (rec.x_studio_snacks_id, rec.x_studio_snacks_quantity),
                (rec.x_studio_cake_buffet_id, rec.x_studio_cake_buffet_quantity),
            ]: 
                if not product:
                    continue

                if not quantity:
                    quantity = 1

                section_name = product.x_studio_section
                if not section_name:
                    section_name = product.name # Could change it to simply 'Other'

                if section_name not in sections:
                    sections[section_name] = []
                
                sections[section_name].append((product, quantity))

            # Many2Many Scenario
            for m2m_fields in [
                rec.x_studio_room_equipment_ids, rec.x_studio_extras_ids
            ]:
                for product in m2m_fields: # Many2Many
                    section_name = product.x_studio_section
                    if not section_name:
                        section_name = product.name # Could change it to simply 'Other'

                    if section_name not in sections:
                        sections[section_name] = []
                    
                    sections[section_name].append((product, 1))

            # Adding to order_line
            field_vals['order_line'] = []
            for key, value in sections.items():
                field_vals['order_line'].append(
                        (0, 0, {
                            'name': key,
                            'display_type': 'line_section'
                        })
                    )
                for tup in value:
                    field_vals['order_line'].append(
                    (0, 0, {
                        'product_id': tup[0].id,
                        'product_uom_qty': tup[1],
                    })
                )
                    
            self.env['sale.order'].create(field_vals)

class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.constrains('email')
    def _check_email_unique_ci(self):
        for rec in self:
            if self._context.get('uid', None):
                return

            if rec.email:
                email = rec.email.strip().lower()
                # domain: exclude current record, case-insensitive equality
                domain = [
                    ('id', '!=', rec.id),
                    ('email', '=ilike', email),
                ]
                if self.search_count(domain):
                    raise ValidationError(
                        _('Email "%s" is already used by another contact.') % email
                    )
