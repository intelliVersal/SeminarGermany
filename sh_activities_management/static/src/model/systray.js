/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ActivityMenu } from "@mail/core/web/activity_menu";
import { useService } from "@web/core/utils/hooks";

patch(ActivityMenu.prototype, {
    setup() {
        super.setup(...arguments);
        this.action = useService("action");
    },

    onClickRedirectRecurringActivity() {
        this.action.doAction({
            name: "Recurrent Activity",
            type: "ir.actions.act_window",
            view_mode: "list,form",
            res_model: "sh.recurring.activities",
            views: [[false, "list"], [false, "form"]],
        });
    },
});