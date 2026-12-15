/** @odoo-module **/

import {GanttModel} from "@web_gantt/gantt_model";
import {deserializeDateTime, serializeDate, serializeDateTime} from "@web/core/l10n/dates";

export class RentingGanttModel extends GanttModel {

    /**
     * Fetch note records that overlap the currently visible date range.
     */
    async _fetchNotes(metaData, data) {
        try {
            const NotesData = await this.orm.searchRead(
                'liklee_renting_gantt.note',
                [
                    ['pickup_date', '<=', serializeDateTime(metaData.stopDate)],
                    ['return_date', '>=', serializeDateTime(metaData.startDate)],
                ],
                ['id', 'display_name', 'pickup_date', 'return_date', 'note', 'note_date', 'note_text'],
                {
                    order: 'pickup_date ASC',
                }
            );
            data.rentingNotesData = NotesData;
            data.rentingNotesData_by_date = {};
            for (const rec of NotesData) {
                const key = rec.note_date;  // already "YYYY-MM-DD", no timezone conversion needed
                data.rentingNotesData_by_date[key] = rec;
            }
        } catch (e) {
            console.error('[RENTING] _fetchNotes failed:', e);
            data.rentingNotesData = [];
            data.rentingNotesData_by_date = {};
        }
    }

    /**
     * @override
     * In Odoo 19, _fetchDataPostProcess may not return a Promise.
     * We override fetchData instead to guarantee our async work completes
     * before the model signals readiness to the renderer.
     */
    async _fetchData(metaData, additionalContext) {
        await super._fetchData(metaData, additionalContext);
        // this.data is now fully populated by the base _fetchData
        if (!this.orm.isSample) {
            await this._fetchNotes(metaData, this.data);
            await this._enrichRecordsWithProductNames(metaData, this.data);
        }
    }

    /**
     * Enrich each record's display_name with full product info from its sale.order.
     */
    async _enrichRecordsWithProductNames(metaData, data) {
        if (!data.records || !data.records.length) return;
        const lineIds = data.records.map(r => r.id).filter(Boolean);
        if (!lineIds.length) return;
        try {
            const lines = await this.orm.read(
                'sale.order.line',
                lineIds,
                ['id', 'order_id', 'product_id', 'name', 'rental_start_date', 'rental_return_date']
            );
            const orderIds = [...new Set(lines.map(l => l.order_id[0]).filter(Boolean))];
            if (!orderIds.length) return;
            const allOrderLines = await this.orm.searchRead(
                'sale.order.line',
                [['order_id', 'in', orderIds]],
                ['id', 'order_id', 'product_id', 'name', 'rental_start_date', 'rental_return_date'],
                {}
            );
            const orderProductMap = {};
            for (const ol of allOrderLines) {
                const oid = ol.order_id[0];
                if (!orderProductMap[oid]) orderProductMap[oid] = [];
                orderProductMap[oid].push(ol.product_id ? ol.product_id[1] : ol.name);
            }
            const lineOrderMap = {};
            for (const l of lines) {
                lineOrderMap[l.id] = l.order_id[0];
            }
            for (const record of data.records) {
                const orderId = lineOrderMap[record.id];
                if (orderId && orderProductMap[orderId]) {
                    record.__productNames = orderProductMap[orderId];
                    record.__orderId = orderId;
                }
            }
        } catch (e) {
            console.warn('[RENTING] Product name enrichment failed:', e);
        }
    }
}