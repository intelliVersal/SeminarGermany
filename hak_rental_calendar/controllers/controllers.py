# -*- coding: utf-8 -*-
# ─────────────────────────────────────────────────────────────────────────────
# Odoo 19 Upgrade Notes – controllers/controllers.py
#
#   No active HTTP controllers are used by this module.
#   The scaffold routes below reference the model
#   `hak_rental_calendar.hak_rental_calendar` which was NEVER defined in this
#   module (only the default scaffold template code), so they remain commented
#   out, exactly as in Odoo 17.
#
#   If you need to add HTTP endpoints in the future, use the standard pattern:
#       from odoo import http
#       class MyController(http.Controller):
#           @http.route('/my/route', auth='user', type='http')
#           def my_handler(self, **kw):
#               ...
# ─────────────────────────────────────────────────────────────────────────────

# from odoo import http


# class HakRentalCalendar(http.Controller):
#     @http.route('/hak_rental_calendar/hak_rental_calendar', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/hak_rental_calendar/hak_rental_calendar/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('hak_rental_calendar.listing', {
#             'root': '/hak_rental_calendar/hak_rental_calendar',
#             'objects': http.request.env['hak_rental_calendar.hak_rental_calendar'].search([]),
#         })

#     @http.route('/hak_rental_calendar/hak_rental_calendar/objects/<model("hak_rental_calendar.hak_rental_calendar"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('hak_rental_calendar.object', {
#             'object': obj
#         })
