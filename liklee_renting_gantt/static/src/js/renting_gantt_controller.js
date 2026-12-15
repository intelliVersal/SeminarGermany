/** @odoo-module **/
// NOTE: The old Odoo 17 alias syntax:
//   /** @odoo-module alias=liklee_renting_gantt.RentingGanttController **/
// is deprecated in Odoo 18/19. Standard ES module imports are used instead.

import { GanttController } from "@web_gantt/gantt_controller";
import { _t } from "@web/core/l10n/translation";

export class RentingGanttController extends GanttController {
    _onNotePillClicked(ev) {
        ev.stopPropagation();
        // Future: open note form dialog on pill click
    }

    _onNoteButtonAddClicked(ev) {
        ev.stopPropagation();
        // Future: open note creation dialog on add button click
    }
}
