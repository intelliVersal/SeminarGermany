/** @odoo-module **/

import {Component, useState, onWillStart} from "@odoo/owl";
import {registry} from "@web/core/registry";
import {useService} from "@web/core/utils/hooks";
import {user} from "@web/core/user";   // ← replaces useService("user")

class ActivityDashboard extends Component {
    static template = "activity_dashboard.dashboard";
    static props = ["*"];

    setup() {
        this.action = useService("action");
        this.orm = useService("orm");
        // No useService("user") — use the imported user object directly

        this.state = useState({
            filterDate: "",
            filterUser: "",
            filterSupervisor: "",
            startDate: "",
            endDate: "",
            filterModel: "",
            filterRecord: "",
            filterType: "",
            showStartDate: false,
            showSupervisor: false,
            showUser: false,
            activityTypes: [],
            users: [],
            documentModels: [],
            showDocumentModel: false,
            countHtml: "",
            todoHtml: "",
            allHtml: "",
            completedHtml: "",
            overdueHtml: "",
            cancelledHtml: "",
            showModal: false,
            feedbackActivityId: null,
            feedback: "",
        });

        onWillStart(async () => {
            await this._loadInitialData();
        });
    }

    async _loadInitialData() {
        // In Odoo 19, user.hasGroup() is a direct async function
        const [isSupervisor, isManager] = await Promise.all([
            user.hasGroup("sh_activities_management.group_activity_supervisor"),
            user.hasGroup("sh_activities_management.group_activity_manager"),
        ]);

        this.state.showSupervisor = isSupervisor || isManager;
        this.state.showUser = isSupervisor || isManager;

        const [types, users, models] = await Promise.all([
            this.orm.call("activity.dashboard", "sh_get_activity_types", []),
            this.orm.call("activity.dashboard", "get_user_list", []),
            this.orm.call("activity.dashboard", "get_document_models", []),
        ]);

        this.state.activityTypes = types || [];
        this.state.users = users || [];
        if (models && models.length) {
            this.state.documentModels = models;
            this.state.showDocumentModel = true;
        }

        await this._renderTables();
    }

    _buildArgs(pageOverrides = {}) {
        return [
            this.state.filterDate,
            this.state.filterUser,
            this.state.startDate,
            this.state.endDate,
            this.state.filterSupervisor,
            pageOverrides.all || 1,
            this.state.filterModel,
            this.state.filterRecord,
            this.state.filterType,
        ];
    }

    async _renderTables(pages = {}) {
        const base = this._buildArgs(pages);
        const mkArgs = (page) => {
            const a = [...base];
            a[5] = page || 1;
            return a;
        };

        const [countHtml, todoHtml, allHtml, completedHtml, overdueHtml, cancelledHtml] =
            await Promise.all([
                this.orm.call("activity.dashboard", "get_sh_crm_activity_all_count_tbl", base),
                this.orm.call("activity.dashboard", "get_sh_crm_activity_todo_tbl", base),
                this.orm.call("activity.dashboard", "get_sh_crm_activity_all_tbl", base),
                this.orm.call("activity.dashboard", "get_sh_crm_activity_completed_tbl", mkArgs(pages.completed)),
                this.orm.call("activity.dashboard", "get_sh_crm_activity_overdue_tbl", mkArgs(pages.overdue)),
                this.orm.call("activity.dashboard", "get_sh_crm_activity_cancelled_tbl", mkArgs(pages.cancelled)),
            ]);

        this.state.countHtml = countHtml || "";
        this.state.todoHtml = todoHtml || "";
        this.state.allHtml = allHtml || "";
        this.state.completedHtml = completedHtml || "";
        this.state.overdueHtml = overdueHtml || "";
        this.state.cancelledHtml = cancelledHtml || "";
    }

    async onFilterChange() {
        await this._renderTables();
    }

    async onDateFilterChange(ev) {
        const val = ev.target.value;
        this.state.filterDate = val;
        this.state.showStartDate = val === "custom";
        await this._renderTables();
    }

    async _openActivityList(name, domain) {
        this.action.doAction({
            name,
            type: "ir.actions.act_window",
            res_model: "mail.activity",
            view_mode: "list,form",
            views: [[false, "list"], [false, "form"]],
            domain: [...domain, "|", ["active", "=", false], ["active", "=", true]],
            target: "current",
        });
    }

    async onTableClick(ev) {
        const btn = ev.target.closest("[data-action]");
        if (!btn) return;
        ev.stopPropagation();
        ev.preventDefault();

        const act = btn.dataset.action;
        const id = parseInt(btn.dataset.id);

        if (act === "done") {
            this.state.feedbackActivityId = id;
            this.state.showModal = true;
        } else if (act === "cancel") {
            await this.orm.call("mail.activity", "action_cancel", [[id]]);
            await this._renderTables();
        } else if (act === "unarchive") {
            await this.orm.write("mail.activity", [id], {active: true});
            await this._renderTables();
        } else if (act === "edit") {
            this.action.doAction({
                type: "ir.actions.act_window",
                res_model: "mail.activity",
                res_id: id,
                view_mode: "form",
                views: [[false, "form"]],
                target: "new",
            });
        } else if (act === "view-origin") {
            const [rec] = await this.orm.read("mail.activity", [id], ["res_model", "res_id"]);
            if (rec) {
                this.action.doAction({
                    type: "ir.actions.act_window",
                    res_model: rec.res_model,
                    res_id: rec.res_id,
                    view_mode: "form",
                    views: [[false, "form"]],
                    target: "current",
                });
            }
        } else if (act === "page") {
            const table = btn.dataset.table;
            const page = parseInt(btn.dataset.page);
            await this._renderTables({[table]: page});
        } else if (act === "all") {
            await this._openActivityList("All Activities", []);
        } else if (act === "planned") {
            await this._openActivityList("Planned Activities", [["sh_state", "=", "planned"]]);
        } else if (act === "completed") {
            await this._openActivityList("Completed Activities", [["sh_state", "=", "done"]]);
        } else if (act === "overdue") {
            await this._openActivityList("Overdue Activities", [["sh_state", "=", "overdue"]]);
        } else if (act === "cancelled") {
            await this._openActivityList("Cancelled Activities", [["sh_state", "=", "cancel"]]);
        } else if (act === "view") {
            this.action.doAction({
                type: "ir.actions.act_window",
                res_model: "mail.activity",
                res_id: id,
                view_mode: "form",
                views: [[false, "form"]],
                target: "new",
            });
        }
    }

    async onSubmitFeedback() {
        if (this.state.feedbackActivityId) {
            await this.orm.call(
                "mail.activity",
                "action_done",
                [[this.state.feedbackActivityId]],
                {feedback: this.state.feedback}
            );
        }
        this.state.showModal = false;
        this.state.feedback = "";
        this.state.feedbackActivityId = null;
        await this._renderTables();
    }

    onCloseModal() {
        this.state.showModal = false;
        this.state.feedback = "";
        this.state.feedbackActivityId = null;
    }
}

registry.category("actions").add("activity_dashboard.dashboard", ActivityDashboard);