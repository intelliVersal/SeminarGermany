/** @odoo-module **/

import { CalendarModel } from "@web/views/calendar/calendar_model";

export class SaleCalendarModel extends CalendarModel {
    setup(params, { dialog }) {
        super.setup(...arguments);
        // this.dialog = dialog;
    }
}

// Odoo 19: Safe spread — CalendarModel.services may be undefined
// in OWL-based architecture where services are injected via useService().
SaleCalendarModel.services = [...(CalendarModel.services || []), "dialog", "orm"];
