odoo.define('liklee_renting_gantt.GanttView', function(require) {
	'use strict';

	const viewRegistry = require('web.view_registry');
	const GanttView = require('web_gantt.GanttView');
	const GanttController = require('web_gantt.GanttController');

	var RentingGanttController = GanttController.extend({
		template: "liklee_renting_gantt.RentingGanttView"
	});

	const RentingGanttView = GanttView.extend({
		config: Object.assign({}, GanttView.prototype.config, {
			Controller: RentingGanttController,
		}),
	});

	viewRegistry.add('renting_gantt', RentingGanttView);
	return RentingGanttView;
});