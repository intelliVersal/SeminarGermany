/** @odoo-module **/
// NOTE: The old Odoo 17 alias syntax:
//   /** @odoo-module alias=liklee_renting_gantt.RentingGanttView **/
// is deprecated in Odoo 18/19. Standard ES module imports are used instead.

import { ganttView } from "@web_gantt/gantt_view";
import { RentingGanttRenderer } from "./renting_gantt_renderer";
import { RentingGanttModel } from "./renting_gantt_model";
import { registry } from "@web/core/registry";

const viewRegistry = registry.category("views");

const RentingGanttView = {
    ...ganttView,
    Renderer: RentingGanttRenderer,
    Model: RentingGanttModel,
};

viewRegistry.add("renting_gantt", RentingGanttView);
