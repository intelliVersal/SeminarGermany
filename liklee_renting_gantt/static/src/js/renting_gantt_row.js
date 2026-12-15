// =============================================================================
// NOT USED IN ODOO 19 ANYMORE
// This file used the legacy OWL Widget.extend() pattern and imported
// 'web_gantt.GanttRow' which relied on the old Odoo 16/17 legacy JS framework.
// In Odoo 18+, the legacy Widget system was fully removed. The GanttRow
// component is now an OWL Component class in @web_gantt. If GanttRow
// customization is needed in Odoo 19, create a new OWL Component extending
// the Odoo 19 GanttRow using: import { GanttRow } from "@web_gantt/gantt_row";
// =============================================================================

// /** @odoo-module alias=liklee_renting_gantt.RentingGanttRow **/
//
// import GanttRow from 'web_gantt.GanttRow';
//
// const { DateTime } = luxon;
//
//
// const RentingGanttRow = GanttRow.extend({
// 	template: 'RentingGanttView.Row',
//
// 	init(parent, pillsInfo, viewInfo, options) {
// 		this._super(...arguments);
// 		//const isGroupedByResource = pillsInfo.groupedByField === 'resource_id';
// 		//const isEmptyGroup = pillsInfo.groupId === 'empty';
// 		//this.employeeID = (this.progressBar && this.progressBar.employee_id) || false;
// 		//this.isResourceMaterial = !!(this.progressBar && this.progressBar.is_material_resource);
// 		//this.showEmployeeAvatar = !this.isResourceMaterial && (isGroupedByResource && !isEmptyGroup && !!this.employeeID);
// 	},
//
//
//
// });
//
// export default RentingGanttRow;
