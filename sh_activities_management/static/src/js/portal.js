/** @odoo-module **/

import publicWidget from "@web/legacy/js/public/public_widget";
import { _t } from "@web/core/l10n/translation";

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

/**
 * HTTP POST to a controller route (type='http').
 * Automatically appends CSRF token required by Odoo 19.
 */
async function httpPost(url, data) {
    const formData = new FormData();
    for (const [key, val] of Object.entries(data)) {
        if (val !== undefined && val !== null) {
            formData.append(key, val);
        }
    }
    formData.append('csrf_token', odoo.csrf_token);
    const response = await fetch(url, { method: 'POST', body: formData });
    return response.json();
}

/**
 * JSON-RPC POST to a controller route (type='json').
 */
async function jsonRpc(route, params) {
    const response = await fetch(route, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            jsonrpc: '2.0',
            method: 'call',
            id: Math.floor(Math.random() * 1e6),
            params: params,
        }),
    });
    const data = await response.json();
    return data.result;
}

// ---------------------------------------------------------------------------
// Portal Widget
// ---------------------------------------------------------------------------

publicWidget.registry.sh_activities_management_activity_portal = publicWidget.Widget.extend({

    selector: ".js_cls_schedule_create,.sh_create_activity_view,.sh_activity_view,.sh_activity_list_view,.sh_activity_kanban_view,.js_cls_activity_form_view",

    events: {
        'click .activity_kanban_layout':            '_openkanbanlayout',
        'click .activity_list_layout':              '_openlistlayout',
        'click #click_edit_activity':               '_editactivityform',
        'refresh .sh_activities_management_activity_portal': '_setdefaullayout',
        'click #click_create_activity':             '_create_activity',
        'click .js_cls_save_view':                  '_save_view',
        'click .js_cls_done_view':                  '_done_view',
        'click .js_close_popup':                    '_onCloseClick',
        'click .js_cls_action_done':                '_action_done',
        'click .action_cancel':                     '_action_close',
        'click .js_cls_schedule_activity':          '_action_schedule',
        'click .view_cancel':                       '_action_cancel',
        'click #create_activity':                   '_action_schedule_create',
        'click #view_schedule_next_schedule':       '_schedule_next_create',
        'change #relt_doc_name':                    'relt_document_onchange',
        'change #relt_doc_data':                    'get_doc_name',
    },

    // -----------------------------------------------------------------------
    // Lifecycle
    // -----------------------------------------------------------------------

    start: function () {
        this._setdefaullayout();
        $(".sh_custom_user_ids").multiselect({
            enableCaseInsensitiveFiltering: true,
            selectedClass: 'active',
        });
        return this._super();
    },

    // -----------------------------------------------------------------------
    // Layout
    // -----------------------------------------------------------------------

    _openkanbanlayout: function (ev) {
        this.$(".sh_activity_list_view").hide();
        this.$('.sh_activity_kanban_view').show();
        this.$('.activity_list_layout').removeClass("add_focus");
        this.$('.activity_kanban_layout').addClass("add_focus");
        window.sessionStorage.removeItem("list");
        window.sessionStorage.setItem('kanban', 'sh_activity_kanban_view');
    },

    _openlistlayout: function (ev) {
        this.$('.sh_activity_kanban_view').hide();
        this.$('.sh_activity_list_view').show();
        this.$('.activity_kanban_layout').removeClass("add_focus");
        this.$('.activity_list_layout').addClass("add_focus");
        window.sessionStorage.removeItem("kanban");
        window.sessionStorage.setItem('list', 'sh_activity_list_view');
    },

    _setdefaullayout: function (ev) {
        if (window.sessionStorage.getItem('kanban')) {
            this._openkanbanlayout();
        } else if (window.sessionStorage.getItem('list')) {
            this._openlistlayout();
        } else {
            this._openkanbanlayout();
        }
    },

    // -----------------------------------------------------------------------
    // Activity Create / Edit / Done / Cancel
    // -----------------------------------------------------------------------

    _create_activity: function (ev) {
        var form = $('.js_cls_schedule_view').find('.js_cls_schedule_create');
        form.modal("show");
    },

    _save_view: async function (ev) {
        var $target = $(ev.currentTarget);
        var id = $target.data('id');
        var form = $(ev.currentTarget).closest('.js_cls_activity_form_view').find('.js_cls_form_input');

        var vals = {
            'id':                   id,
            'doc_name':             form.find("#doc_name").val(),
            'due_date':             form.find("#duedate").val(),
            'rel_doc_name':         form.find("#relt_doc_name").val(),
            'duedatereminder':      form.find("#duedatereminder").val(),
            'link_activity_type_id': form.find("#link_activity_type_id").val(),
            'assigned_to':          form.find("#assigned_to").val(),
            'complete_date':        form.find("#complete_date").val(),
            'user_ids':             form.find("#user_ids").val(),
            'summary':              form.find("#summary").val(),
            'supervisor':           form.find("#supervisor").val(),
            'reminders':            form.find("#reminders").val(),
            'activity_tags':        form.find("#activity_tags").val(),
            'lognote':              form.find("#lognote").val(),
            'act_id':               form.find("#act_id").val(),
        };

        await httpPost("/save_record_action", vals);
        $(ev.currentTarget).closest('.js_cls_activity_form_view').find('.js_cls_msg').removeClass("d-none");
    },

    _done_view: function (ev) {
        var form = $(ev.currentTarget).closest('.js_cls_activity_form_view').find('.js_cls_feedback');
        form.modal("show");
        form.find('#view_done_schedule_feedback').on('click', function () {
            $(ev.currentTarget).closest('.js_cls_activity_form_view').find('.js_cls_schedule_form_view').modal("show");
        });
    },

    _action_done: async function (ev) {
        var id = $(ev.currentTarget).data('id');
        var feedbackWrap = $(ev.currentTarget).closest('.js_cls_activity_form_view').find('.js_cls_feedback');
        var vals = {
            'id':           id,
            'feedback':     feedbackWrap.find("#feedback").val(),
            'assigned_to':  feedbackWrap.find("#assigned_to").val(),
        };

        const datas = await httpPost("/done-activity", vals);
        if (datas.hasOwnProperty('success')) {
            feedbackWrap.modal().hide();
            location.reload();
        } else {
            feedbackWrap.find("#alert").append("<b>" + _t("Feedback is Required!") + "</b>");
        }
    },

    _action_close: function (ev) {
        var form = $(ev.currentTarget).closest('.js_cls_activity_form_view').find('.js_cls_feedback');
        form.modal().hide();
        location.reload();
    },

    _action_cancel: async function (ev) {
        var id = $(ev.currentTarget).data('id');
        var form = $(ev.currentTarget).closest('.js_cls_activity_form_view');
        var vals = {
            'id':           id,
            'assigned_to':  form.find("#assigned_to").val(),
        };

        const datas = await httpPost("/cancel-activity", vals);
        if (datas.hasOwnProperty('success')) {
            location.reload();
        } else {
            form.find('.js_cls_msg').removeClass("d-none");
        }
    },

    _action_schedule_create: async function (ev) {
        var form = $('.js_cls_schedule_view').find('.js_cls_schedule_create');
        var vals = {
            'doc_name':             form.find("#doc_name").val(),
            'due_date':             form.find("#duedate").val(),
            'rel_doc_name':         form.find("#relt_doc_name").find(":selected").attr("id"),
            'relt_doc_data':        form.find("#relt_doc_data").find(":selected").attr("id"),
            'duedatereminder':      form.find("#duedatereminder").val(),
            'link_activity_type_id': form.find("#link_activity_type_id").val(),
            'assigned_to':          form.find("#assigned_to").val(),
            'complete_date':        form.find("#complete_date").val(),
            'user_ids':             form.find("#user_ids").val(),
            'summary':              form.find("#summary").val(),
            'supervisor':           form.find("#supervisor").val(),
            'reminders':            form.find("#reminders").val(),
            'activity_tags':        form.find("#activity_tags").find(":selected").attr("id"),
            'lognote':              form.find("#lognote").val(),
            'act_id':               form.find("#act_id").find(":selected").attr("id"),
        };

        const datas = await httpPost("/create_activity", vals);
        if (datas.hasOwnProperty('success')) {
            location.reload();
        }
    },

    _schedule_next_create: async function (ev) {
        var form = $(ev.currentTarget).closest('.js_cls_schedule_form_view');
        var vals = {
            'doc_name':             form.find("#doc_name").val(),
            'due_date':             form.find("#duedate").val(),
            'rel_doc_name':         form.find("#relt_doc_name").val(),
            'relt_doc_data':        form.find("#relt_doc_data").val(),
            'duedatereminder':      form.find("#duedatereminder").val(),
            'link_activity_type_id': form.find("#link_activity_type_id").val(),
            'assigned_to':          form.find("#assigned_to").val(),
            'complete_date':        form.find("#complete_date").val(),
            'user_ids':             form.find("#user_ids").val(),
            'summary':              form.find("#summary").val(),
            'supervisor':           form.find("#supervisor").val(),
            'reminders':            form.find("#reminders").val(),
            'activity_tags':        form.find("#activity_tags").find(":selected").attr("id"),
            'lognote':              form.find("#lognote").val(),
            'act_id':               form.find("#act_id").find(":selected").attr("id"),
        };

        const datas = await httpPost("/create_activity_next", vals);
        if (datas.hasOwnProperty('success')) {
            location.reload();
        }
    },

    _action_schedule: async function (ev) {
        var id = $(ev.currentTarget).data('id');
        var form = $(ev.currentTarget).closest('.js_cls_activity_form_view');
        var vals = {
            'id':           id,
            'assigned_to':  form.find("#assigned_to").val(),
        };

        const datas = await httpPost("/done_schedule_next_activity", vals);
        if (datas.hasOwnProperty('success')) {
            form.find('.js_cls_schedule_form_view').modal("show");
        }
    },

    // Note: _change_model_data had an undefined 'vals' bug in the original.
    // Route kept as stub — implement vals collection before using.
    _change_model_data: async function (ev) {
        // var relt_doc_name = $("#relt_doc_name").find(":selected").attr("id");
        // TODO: collect vals then call: await httpPost("/done-activity", vals);
    },

    // -----------------------------------------------------------------------
    // Related Document Onchange (JSON-RPC routes)
    // -----------------------------------------------------------------------

    relt_document_onchange: async function (event) {
        var search_id = $("#relt_doc_name").find(":selected").attr("id");
        const result = await jsonRpc("/relt_document_onchange", { search_id: search_id });

        if (result) {
            var parsed = JSON.parse(result);
            $("#relt_doc_data").empty();
            $("#doc_name").empty();

            var res_id = ($("#relt_doc_data").data("res_id") || "") + "rec_id";
            for (const [key, value] of Object.entries(parsed)) {
                var selected = (res_id === key) ? "selected" : "";
                $("#relt_doc_data").append(
                    `<option ${selected} value="${key}" id="${key}">${value}</option>`
                );
            }
        }
    },

    get_doc_name: function (event) {
        var doc_name = $("#relt_doc_data").find(":selected").text();
        $(document).find("#doc_name").val(doc_name);
    },

    get_relateddocumentdata: async function (event) {
        var dialog_search_id = $("#relateddocument").find(":selected").attr("id");
        const result = await jsonRpc("/get_relateddocumentdata", { dialog_search_id: dialog_search_id });

        if (result) {
            var parsed = JSON.parse(result);
            $("#relateddocumentdata").empty();
            $("#documentname").empty();
            for (const [key, value] of Object.entries(parsed)) {
                $("#relateddocumentdata").append(
                    `<option value="${key}" id="${key}">${value}</option>`
                );
            }
        }
    },

    get_documentname: function (event) {
        var documentname = $("#relateddocumentdata").find(":selected").text();
        $(document).find("#documentname").val(documentname);
    },
});