# -*- coding: utf-8 -*-
# from odoo import http


# class LikleeRentingGantt(http.Controller):
#     @http.route('/liklee_renting_gantt/liklee_renting_gantt', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/liklee_renting_gantt/liklee_renting_gantt/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('liklee_renting_gantt.listing', {
#             'root': '/liklee_renting_gantt/liklee_renting_gantt',
#             'objects': http.request.env['liklee_renting_gantt.liklee_renting_gantt'].search([]),
#         })

#     @http.route('/liklee_renting_gantt/liklee_renting_gantt/objects/<model("liklee_renting_gantt.liklee_renting_gantt"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('liklee_renting_gantt.object', {
#             'object': obj
#         })
