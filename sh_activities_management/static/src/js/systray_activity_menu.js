/** @odoo-module **/

import { ActivityMenu } from "@mail/core/web/activity_menu";
import { patch } from "@web/core/utils/patch";

patch(ActivityMenu.prototype, {

    /**
     * @override
     */
    onClickActivityFilter(ev) {
        const el = ev.currentTarget;
        const resModel = el.dataset.resModel;
        const filter = el.dataset.filter;
        const modelName = el.dataset.modelName;

        // --- Multi-company guard ---
        // Read company_id stamped on this notification item by systray.xml
        const notifCompanyId = el.dataset.companyId
            ? parseInt(el.dataset.companyId)
            : null;

        if (notifCompanyId) {
            const activeCompanyIds = this._getActiveCompanyIds();
            if (activeCompanyIds.length && !activeCompanyIds.includes(notifCompanyId)) {
                this.env.services.notification.add(
                    "This notification belongs to a company that is not currently selected. " +
                    "Please switch to that company first.",
                    { type: "warning", title: "Company Mismatch" }
                );
                ev.stopPropagation();
                ev.preventDefault();
                return;
            }
        }
        // --- end guard ---

        let domain = [];
        try {
            domain = el.dataset.domain ? JSON.parse(el.dataset.domain) : [];
        } catch (e) {
            domain = [];
        }

        if (resModel === "note.note") {
            if (filter === "my") {
                this.action.doAction({
                    type: 'ir.actions.act_window',
                    name: modelName,
                    res_model: resModel,
                    views: [[false, 'kanban'], [false, 'form'], [false, 'list']],
                }, { clearBreadcrumbs: true });
            } else {
                super.onClickActivityFilter(ev);
            }

        } else if (resModel === "crm.lead") {
            const context = { force_search_count: 1 };
            if (filter === 'my') {
                context['search_default_activities_overdue'] = 1;
                context['search_default_activities_today'] = 1;
            } else {
                context['search_default_activities_' + filter] = 1;
            }
            this.action.doAction('crm.crm_lead_action_my_activities', {
                additionalContext: context,
                clearBreadcrumbs: true,
            });

        } else if (resModel === "calendar.event" && filter === "my") {
            this.action.doAction('calendar.action_calendar_event', {
                additionalContext: {
                    default_mode: 'day',
                    search_default_mymeetings: 1,
                },
                clearBreadcrumbs: true,
            });

        } else {
            const context = { force_search_count: 1 };
            if (filter === 'my') {
                context['search_default_activities_overdue'] = 1;
                context['search_default_activities_today'] = 1;
            } else {
                context['search_default_activities_' + filter] = 1;
            }

            let actDomain = [
                ['activity_ids.user_id', '=', this.user.userId],
                ['activity_ids.active', '=', true],
            ];
            if (domain.length) {
                actDomain = actDomain.concat(domain);
            }

            this.action.doAction({
                type: 'ir.actions.act_window',
                name: modelName,
                res_model: resModel,
                views: [[false, 'list'], [false, 'form']],
                search_view_id: [false],
                domain: actDomain,
                context: context,
            }, { clearBreadcrumbs: true });
        }
    },

    /**
     * Returns an array of currently active company IDs by reading the
     * `cids` URL search parameter (Odoo 19 standard for multi-company).
     * @returns {number[]}
     */
    _getActiveCompanyIds() {
        try {
            const url = new URL(window.location.href);
            const cids = url.searchParams.get("cids");
            if (cids) {
                return cids.split(",").map(Number);
            }
            // Fallback: read from session info
            const allowed = odoo.__session_info__?.user_companies?.allowed_companies;
            if (allowed) {
                return Object.keys(allowed).map(Number);
            }
        } catch (e) {
            // ignore parse errors
        }
        return [];
    },
});