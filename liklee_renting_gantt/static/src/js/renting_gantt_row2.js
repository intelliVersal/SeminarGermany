// =============================================================================
// NOT USED IN ODOO 19 ANYMORE
// This file used the legacy Widget.extend() API imported from
// '@web/legacy/js/core/widget'. The Odoo legacy widget system
// (Widget, do_action, custom_events, etc.) was deprecated in Odoo 17
// and completely removed in Odoo 18/19.
// If the row-level Gantt functionality (pill click, cell hover, add button)
// is needed in Odoo 19, it must be rewritten as a proper OWL Component
// class extending the appropriate @web_gantt component.
// =============================================================================

// /** @odoo-module alias=liklee_renting_gantt.RentingGanttRow2 **/
// 
// import Widget from "@web/legacy/js/core/widget";
// import { _t } from "@web/core/l10n/translation";
// const { DateTime } = luxon;
// 
// 
// const RentingGanttRow2 = Widget.extend({
// 	template: 'RentingGanttView.Row2',
// 
// 	events: {
// 		'click .o_gantt_pill_renting': '_onPillClicked',
// 
// 		'mouseleave': '_onMouseLeave',
// 		'mousemove .o_gantt_cell': '_onMouseMove',
// 
// 		'click .o_gantt_cell_buttons > div > .o_gantt_cell_add': '_onButtonAddClicked',
// 	},
// 
// 	NB_GANTT_RECORD_COLORS: 12,
// 	LEVEL_LEFT_OFFSET: 16, // 16 px per level
// 	// This determines the pills height. It needs to be an odd number. If it is not a pill can
// 	// be dropped between two rows without the droppables drop method being called (see tolerance: 'intersect').
// 	LEVEL_TOP_OFFSET: 31, // 31 px per level
// 	POPOVER_DELAY: 260,
// 
// 	init(parent, pillsInfo, viewInfo, options) {
// 		this._super(...arguments);
// 		var self = this;
// 
// 		this.pills = _.map(pillsInfo.pills, _.clone);
// 
// 		this.viewInfo = viewInfo;
// 		this.state = viewInfo.state;
// 
// 		this.options = options;
// 		this.options.canCreate = true,
// 			this.options.canEdit = false,
// 			this.SCALES = options.scales;
// 		this.isGroup = options.isGroup;
// 
// 
// 		this._prepareSlots();
// 		this._insertIntoSlot();
// 		this._calculateLevel();
// 		//console.log(this.slots);
// 
// 		this.isMobile = this.env.isSmall;
// 		const standardHeight = (this.isMobile ? (this.level > 0 ? this.level : 1) : this.level) * (this.LEVEL_TOP_OFFSET + 3) + (this.level > 0 ? this.level : 0);
// 		this.cellHeight = this.isMobile && this.level <= 1 ? standardHeight * 2 : standardHeight;
// 
// 		this._onPillClicked = _.debounce(this._onPillClicked, 500, true);
// 		this._onButtonAddClicked = _.debounce(this._onButtonAddClicked, 500, true);
// 	},
// 
// 	/**
// 		 * When click on pill open dialog to view record
// 		 *
// 		 * @private
// 		 * @param {MouseEvent} ev
// 		 */
// 	_onPillClicked: function(ev) {
// 		ev.stopPropagation();
// 		var self = this;
// 		this.trigger_up('note_pill_clicked', {
// 			res_id: self.$(ev.currentTarget).data('id')
// 		});
// 
// 	},
// 
// 	/**
// 		 * When click on cell open dialog to create new record with prefilled fields
// 		 *
// 		 * @private
// 		 * @param {MouseEvent} ev
// 		 */
// 	_onButtonAddClicked: function(ev) {
// 		ev.stopPropagation();
// 		var self = this;
// 		var date = moment($(ev.currentTarget).closest('.o_gantt_cell').data('date'));
// 		//console.log(date);
// 		this.trigger_up('note_button_add_clicked', {
// 			note_date:date._i
// 		});
// 		
// 	},
// 
// 	/**
// 		 * When entering a cell, it displays some buttons (but not when resizing
// 		 * another pill, we thus can't use css rules).
// 		 *
// 		 * Note that we cannot do that on the cell mouseenter because we don't enter
// 		 * the cell we moving the mouse on a pill that spans on multiple cells.
// 		 *
// 		 * Also note that we try to *avoid using jQuery* here to reduce the time
// 		 * spent in this function so the whole view doesn't feel sluggish when there
// 		 * are a lot of records.
// 		 *
// 		 * @private
// 		 * @param {MouseEvent} ev
// 		 */
// 	_onMouseMove: function(ev) {
// 		if ((this.options.canCreate || this.options.canEdit) &&
// 			!this.$el[0].classList.contains('o_gantt_dragging')) {
// 			// Pills are part of the cell in which they start. If a pill is
// 			// longer than one cell, and the user is hovering on the right
// 			// side of the pill, the browser will say that the left cell is
// 			// hovered, since the hover event will bubble up from the pill to
// 			// the cell which contains it, hence, the left one. The only way we
// 			// found to target the real cell on which the user is currently
// 			// hovering is calling the costly elementsFromPoint function.
// 			// Besides, this function will not work in the test environment.
// 			var elementsFromPoint = function(x, y) {
// 				if (document.elementsFromPoint)
// 					return document.elementsFromPoint(x, y);
// 				if (document.msElementsFromPoint) {
// 					return Array.prototype.slice.call(document.msElementsFromPoint(x, y));
// 				}
// 			};
// 
// 			var hoveredCell;
// 			if (ev.target.classList.contains('o_gantt_pill') || ev.target.parentNode.classList.contains('o_gantt_pill')) {
// 				elementsFromPoint(ev.pageX, ev.pageY).some(function(element) {
// 					return element.classList.contains('o_gantt_cell') ? ((hoveredCell = element), true) : false;
// 				});
// 			} else {
// 				hoveredCell = ev.currentTarget;
// 			}
// 
// 			if (hoveredCell && hoveredCell != this.lastHoveredCell) {
// 				if (this.lastHoveredCell) {
// 					this.lastHoveredCell.classList.remove('o_hovered');
// 				}
// 				hoveredCell.classList.add('o_hovered');
// 				this.lastHoveredCell = hoveredCell;
// 			}
// 		}
// 	},
// 	/**
// 	 * @private
// 	 */
// 	_onMouseLeave: function() {
// 		// User leaves this row to enter another one
// 		this.$(".o_gantt_cell.o_hovered").removeClass('o_hovered');
// 		this.lastHoveredCell = undefined;
// 	},
// 
// 	/**
// 		 * Prepare the gantt row slots
// 		 *
// 		 * @private
// 		 */
// 	_prepareSlots: function() {
// 		const { interval, time, cellPrecisions } = this.SCALES[this.state.scale];
// 		const precision = this.viewInfo.activeScaleInfo.precision;
// 		const cellTime = cellPrecisions[precision];
// 
// 		function getSlotStyle(cellPart, subSlotUnavailabilities, isToday) {
// 			function color(d) {
// 				if (isToday) {
// 					return d ? 'var(--Gant__DayOff-background-color)' : 'var(--Gant__DayOffToday-background-color)';
// 				}
// 				return d ? 'var(--Gant__DayOff-background-color)' : 'var(--Gant__Day-background-color)';
// 			}
// 			const sum = subSlotUnavailabilities.reduce((acc, d) => acc + d);
// 			if (!sum) {
// 				return '';
// 			}
// 			if (cellPart === sum) {
// 				return `background: ${color(1)}`;
// 			}
// 			if (cellPart === 2) {
// 				const [c0, c1] = subSlotUnavailabilities.map(color);
// 				return `background: linear-gradient(90deg, ${c0} 49%, ${c1} 50%);`
// 			}
// 			if (cellPart === 4) {
// 				const [c0, c1, c2, c3] = subSlotUnavailabilities.map(color);
// 				return `background: linear-gradient(90deg, ${c0} 24%, ${c1} 25%, ${c1} 49%, ${c2} 50%, ${c2} 74%, ${c3} 75%);`
// 			}
// 		}
// 
// 		this.slots = [];
// 
// 		// We assume that the 'slots' (dates) are naturally ordered
// 		// and that unavailabilties have been normalized
// 		// (i.e. naturally ordered and pairwise disjoint).
// 		// A subslot is considered unavailable (and greyed) when totally covered by
// 		// an unavailability.
// 		let index = 0;
// 		for (const date of this.viewInfo.slots) {
// 			const slotStart = date;
// 			const slotStop = date.clone().add(1, interval);
// 			const isToday = date.isSame(new Date(), 'day') && this.state.scale !== 'day';
// 
// 			let slotStyle = '';
// 			/*			if (!this.isGroup && this.unavailabilities.slice(index).length) {
// 							let subSlotUnavailabilities = [];
// 							for (let j = 0; j < this.cellPart; j++) {
// 								const subSlotStart = date.clone().add(j * cellTime, time);
// 								const subSlotStop = date.clone().add((j + 1) * cellTime, time).subtract(1, 'seconds');
// 								let subSlotUnavailable = 0;
// 								for (let i = index; i < this.unavailabilities.length; i++) {
// 									let u = this.unavailabilities[i];
// 									if (subSlotStop > u.stopDate) {
// 										index++;
// 									} else if (u.startDate <= subSlotStart) {
// 										subSlotUnavailable = 1;
// 										break;
// 									}
// 								}
// 								subSlotUnavailabilities.push(subSlotUnavailable);
// 							}
// 							slotStyle = getSlotStyle(this.cellPart, subSlotUnavailabilities, isToday);
// 						}*/
// 
// 			this.slots.push({
// 				isToday: isToday,
// 				style: slotStyle,
// 				hasButtons: !this.isGroup && !this.isTotal,
// 				start: slotStart,
// 				stop: slotStop,
// 				pills: [],
// 			});
// 		}
// 	},
// 	/**
// 	 * Insert the pills into the gantt row slots according to their start dates
// 	 *
// 	 * @private
// 	 */
// 	_insertIntoSlot: function() {
// 		var slotsToFill = this.slots;
// 		this.pills.forEach(function(currentPill) {
// 			var skippedSlots = [];
// 			slotsToFill.some(function(currentSlot) {
// 				//var fitsInThisSlot = currentPill.startDate < currentSlot.stop;
// 				var fitsInThisSlot = moment(currentPill.pickup_date) < currentSlot.stop;
// 				if (fitsInThisSlot) {
// 					currentSlot.pills.push(currentPill);
// 				} else {
// 					skippedSlots.push(currentSlot);
// 				}
// 				return fitsInThisSlot;
// 			});
// 			// Pills are sorted by start date, so any slot that was skipped
// 			// for this pill will not be suitable for any of the next pills
// 			slotsToFill = _.difference(slotsToFill, skippedSlots);
// 		});
// 	},
// 	/**
// 		 * Adapt pills to the range of current gantt view
// 		 * Disable resize feature if date is before the start of the gantt scope
// 		 * Disable resize feature for group rows
// 		 *
// 		 * @private
// 		 */
// 	_adaptPills: function() {
// 		var self = this;
// 		var dateStartField = this.state.dateStartField;
// 		var dateStopField = this.state.dateStopField;
// 		var ganttStartDate = this.state.startDate;
// 		var ganttStopDate = this.state.stopDate;
// 		this.pills.forEach(function(pill) {
// 			var pillStartDate = self._convertToUserTime(pill[dateStartField]);
// 			var pillStopDate = self._convertToUserTime(pill[dateStopField]);
// 			if (pillStartDate < ganttStartDate) {
// 				pill.startDate = ganttStartDate;
// 				pill.disableStartResize = true;
// 			} else {
// 				pill.startDate = pillStartDate;
// 			}
// 			if (pillStopDate > ganttStopDate) {
// 				pill.stopDate = ganttStopDate;
// 				pill.disableStopResize = true;
// 			} else {
// 				pill.stopDate = pillStopDate;
// 			}
// 			// Disable resize feature for groups
// 			if (self.isGroup) {
// 				pill.disableStartResize = true;
// 				pill.disableStopResize = true;
// 			}
// 		});
// 	},
// 	/**
// 		* Convert date to user timezone
// 		*
// 		* @private
// 		* @param {Moment} date
// 		* @returns {Moment} date in user timezone
// 		*/
// 	_convertToUserTime: function(date) {
// 		// we need to change the original timezone (UTC) to take the user
// 		// timezone
// 		return date.clone().local();
// 	},
// 	/**
// 		 * Compute minimal levels required to display all pills without overlapping
// 		 *
// 		 * @private
// 		 */
// 	_calculateLevel: function() {
// 		if (this.isGroup || !this.pills.length) {
// 			// We want shadow pills to overlap each other
// 			this.level = 0;
// 			this.pills.forEach(function(pill) {
// 				pill.level = 0;
// 			});
// 		} else {
// 			// Sort pills according to start date
// 			this.pills = _.sortBy(this.pills, 'startDate');
// 			this.pills[0].level = 0;
// 			var levels = [{
// 				pills: [this.pills[0]],
// 				maxStopDate: this.pills[0].stopDate,
// 			}];
// 			for (var i = 1; i < this.pills.length; i++) {
// 				var currentPill = this.pills[i];
// 				for (var l = 0; l < levels.length; l++) {
// 					if (currentPill.startDate >= levels[l].maxStopDate) {
// 						currentPill.level = l;
// 						levels[l].pills.push(currentPill);
// 						if (currentPill.stopDate > levels[l].maxStopDate) {
// 							levels[l].maxStopDate = currentPill.stopDate;
// 						}
// 						break;
// 					}
// 				}
// 				if (!currentPill.level && currentPill.level != 0) {
// 					currentPill.level = levels.length;
// 					levels.push({
// 						pills: [currentPill],
// 						maxStopDate: currentPill.stopDate,
// 					});
// 				}
// 			}
// 			this.level = levels.length;
// 		}
// 	},
// 
// 
// 
// });
// 
// export default RentingGanttRow2;
