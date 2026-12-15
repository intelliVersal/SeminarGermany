/** @odoo-module **/

import {GanttRenderer} from "@web_gantt/gantt_renderer";
import {_t} from "@web/core/l10n/translation";
import {deserializeDateTime} from "@web/core/l10n/dates";
import {useService} from "@web/core/utils/hooks";

export class RentingGanttRenderer extends GanttRenderer {
    static rentingNoteRowTemplate = "liklee_renting_gantt.GanttRenderer.rentingNoteRow";

    setup() {
        super.setup(...arguments);
        this.actionService = useService("action");
    }

    computeDerivedParams() {
        super.computeDerivedParams();

        const {scale} = this.model.metaData;
        const {id: scaleId} = scale;

        this.rentingNoteRow = false;
        this.rentingNotesData = this.model.data.rentingNotesData || [];
        this.rentingNotesData_by_date = this.model.data.rentingNotesData_by_date || {};

        if (!["week", "month"].includes(scaleId)) {
            return;
        }

        // Create the note row pinned to grid row 1 (the top).
        this.rentingNoteRow = this._buildRentingNoteRow();

        // Shift every real gantt row header down by 1.
        for (const row of this.rows) {
            if (row.grid?.row) {
                row.grid.row = [row.grid.row[0] + 1, row.grid.row[1] + 1];
            }
        }

        // Shift every pill down by 1.  Pills store their own grid.row (set
        // inside processRow, which runs before our override).  Without this
        // step the rental pills render on top of the note row.
        for (const pillId in this.pills) {
            const pill = this.pills[pillId];
            if (pill?.grid?.row) {
                pill.grid.row = [pill.grid.row[0] + 1, pill.grid.row[1] + 1];
            }
        }

        // Keep the total row aligned too.
        if (this.totalRow?.grid?.row) {
            this.totalRow.grid.row = [
                this.totalRow.grid.row[0] + 1,
                this.totalRow.grid.row[1] + 1,
            ];
        }

        // Shift the row-lookup map used by multi-create & cell selection.
        const shiftedRowIdsByFirstRow = {};
        for (const [firstRow, rowId] of Object.entries(this.rowIdsByFirstRow || {})) {
            shiftedRowIdsByFirstRow[String(Number(firstRow) + 1)] = rowId;
        }
        this.rowIdsByFirstRow = shiftedRowIdsByFirstRow;

        // Keep the running counter in sync.
        if (typeof this.currentGridRow === "number") {
            this.currentGridRow += 1;
        }

        // The virtual-grid row heights array needs one extra slot at the front
        // for the notes row.  We insert a 100px row at position 0 so that the
        // CSS grid allocates the right space for grid row 1.
        if (Array.isArray(this.gridRows)) {
            this.gridRows.unshift(100);
        }
    }

    _buildRentingNoteRow() {
        return {
            id: "__renting_note_row__",
            name: _t("Rental Notes"),
            isGroup: false,
            grid: {
                row: [1, 2],
            },
        };
    }

    /**
     * Override getPopoverProps to show real product names instead of IDs.
     * We build a fully static HTML string (no t-foreach) and pass it
     * as a bodyTemplate so GanttCompiler can process it without errors.
     */
    async getPopoverProps(pill) {
        const baseProps = await super.getPopoverProps(pill);

        try {
            const {record} = pill;
            const lineId = record.id;

            const [lineData] = await this.model.orm.read(
                'sale.order.line',
                [lineId],
                ['order_id', 'product_id', 'name']
            );

            if (!lineData || !lineData.order_id) {
                return baseProps;
            }

            const saleOrderId = lineData.order_id[0];

            const [orderData] = await this.model.orm.read(
                'sale.order',
                [saleOrderId],
                ['name', 'partner_id', 'rental_start_date', 'rental_return_date', 'rental_status']
            );

            const allLines = await this.model.orm.searchRead(
                'sale.order.line',
                [['order_id', '=', saleOrderId]],
                ['product_id', 'name'],
                {order: 'id ASC'}
            );

            if (!orderData) {
                return baseProps;
            }

            const formatDt = (dtStr) => {
                if (!dtStr) return '';
                try {
                    return deserializeDateTime(dtStr).toFormat('M/d/yyyy, h:mm a');
                } catch {
                    return dtStr;
                }
            };

            const statusMap = {
                'draft': _t('Draft'),
                'sent': _t('Sent'),
                'sale': _t('Confirmed'),
                'done': _t('Done'),
                'cancel': _t('Cancelled'),
                'pickup_late': _t('Late Pickup'),
                'return_late': _t('Late Return'),
            };
            const statusLabel = statusMap[orderData.rental_status] || orderData.rental_status || '';
            const partnerName = orderData.partner_id ? orderData.partner_id[1] : '';
            const title = partnerName
                ? `${partnerName}, ${orderData.name}`
                : orderData.name;

            // Build fully static product list rows — NO t-foreach
            const productRows = allLines.map(l => {
                const name = l.product_id ? l.product_id[1] : l.name;
                // Escape HTML special chars
                const safe = name.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                return `<li style="list-style:disc;margin-left:16px;">${safe}</li>`;
            }).join('');

            // Build fully static HTML — no OWL directives at all
            const staticHtml = `
                <table style="width:100%;border-collapse:collapse;margin-bottom:8px;">
                    <tr>
                        <td style="font-weight:bold;padding:2px 8px 2px 0;">${_t('Order #')}</td>
                        <td style="padding:2px 0;">${(orderData.name || '').replace(/&/g, '&amp;')}</td>
                    </tr>
                    <tr>
                        <td style="font-weight:bold;padding:2px 8px 2px 0;">${_t('Pickup')}</td>
                        <td style="padding:2px 0;">${formatDt(orderData.rental_start_date)}</td>
                    </tr>
                    <tr>
                        <td style="font-weight:bold;padding:2px 8px 2px 0;">${_t('Return')}</td>
                        <td style="padding:2px 0;">${formatDt(orderData.rental_return_date)}</td>
                    </tr>
                    <tr>
                        <td style="font-weight:bold;padding:2px 8px 2px 0;">${_t('Status')}</td>
                        <td style="padding:2px 0;">${String(statusLabel).replace(/&/g, '&amp;')}</td>
                    </tr>
                </table>
                <div>
                    <strong>${_t('Products:')}</strong>
                    <ul style="margin:4px 0 0 0;padding:0;">${productRows}</ul>
                </div>
            `;

            // Wrap in a t-name node — GanttCompiler requires this exact structure.
            // Use t-out="0" with a raw HTML div — no dynamic directives.
            const xmlString = `<templates>
                <t t-name="gantt-popover">
                    <div class="o_renting_gantt_popover">${staticHtml}</div>
                </t>
            </templates>`;

            const parser = new DOMParser();
            const doc = parser.parseFromString(xmlString, 'text/xml');

            // Check for XML parse errors
            if (doc.querySelector('parsererror')) {
                console.warn('[liklee_renting_gantt] XML parse error in bodyTemplate');
                return baseProps;
            }

            const bodyTemplate = doc.querySelector('[t-name="gantt-popover"]');

            return {
                ...baseProps,
                title,
                displayGenericButtons: true,
                bodyTemplate,
            };

        } catch (e) {
            console.warn('[liklee_renting_gantt] getPopoverProps failed:', e);
            return baseProps;
        }
    }

    async onRentingNoteClicked(date) {
        const rentingNote = this.rentingNotesData_by_date[date];
        if (rentingNote) {
            await this.actionService.doAction(
                {
                    type: 'ir.actions.act_window',
                    name: _t('Note'),
                    target: 'new',
                    res_id: rentingNote.id,
                    context: {
                        'add_renting_gantt_note_date': date,
                        'default_note_date': date,
                    },
                    res_model: 'liklee_renting_gantt.note',
                    views: [[false, 'form']],
                },
                {
                    onClose: async () => {
                        this.env.searchModel.search();
                    },
                }
            );
        }
    }

    async onRentingNoteAdd(date) {
        const rentingNote = this.rentingNotesData_by_date[date];
        await this.actionService.doAction(
            {
                type: 'ir.actions.act_window',
                name: _t('Note'),
                target: 'new',
                ...(rentingNote ? {res_id: rentingNote.id} : {}),
                context: {
                    'add_renting_gantt_note_date': date,
                    'default_note_date': date,
                },
                res_model: 'liklee_renting_gantt.note',
                views: [[false, 'form']],
            },
            {
                onClose: async () => {
                    this.env.searchModel.search();
                },
            }
        );
    }
}