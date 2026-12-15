/** @odoo-module **/
import { calendarView } from "@web/views/calendar/calendar_view";
import { CalendarController } from "@web/views/calendar/calendar_controller";
import { useService } from "@web/core/utils/hooks";
import { registry } from "@web/core/registry";
import { SaleCalendarModel } from "@rental_calender/views/sale_calendar/sale_calendar_model";

export class SaleCalendarController extends CalendarController {

    setup() {
        super.setup();
        this.actionService = useService("action");
    }

    // Odoo 19: async/await required — orm.call() returns a Promise.
    // doAction() needs the resolved value, not a pending Promise.
    async onClickSaleButton() {
        const action = await this.orm.call(
            "sale.order",
            "get_view_id",
        );
        this.actionService.doAction(action);
    }

}
SaleCalendarController.template = "SaleCalendarController";

export const saleCalendarView = {
    ...calendarView,
    Controller: SaleCalendarController,
    // Model: CalendarModel,
    // Renderer: CalendarRenderer,
    buttonTemplate: "rental_calender.SaleCalendarController.controlButtons",
};

registry.category("views").add("sale_calendar", saleCalendarView);
