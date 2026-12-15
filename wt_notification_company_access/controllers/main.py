# -*- coding: utf-8 -*-
from odoo import fields, http
from odoo.http import request


class NotificationController(http.Controller):

    @http.route("/get/model/comapany", methods=["POST"], type="json", auth="user")
    def _get_model_comapany(self, model, thread_id, lastMessage, activeCompanyIds):
        """
        Returns whether the current user is allowed to open the notification
        for the given record, based on their active company context.

        Changed auth from 'public' to 'user' for Odoo 19 security best practices.
        """
        rec_id = request.env[model].sudo().browse(int(thread_id))
        response = rec_id.get_model_comapany(int(lastMessage) if lastMessage else 0, activeCompanyIds)
        return response
