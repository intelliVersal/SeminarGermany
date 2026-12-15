
/** @odoo-module **/

document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(
        'form[data-model_name="crm.lead"]'
    ).forEach(function (form) {
        const urlField = form.querySelector(
            '[name="x_studio_referer"]'
        );

        if (!urlField) {
            return;
        }

        // Capture the full URL of the page containing the form.
        urlField.value = window.location.href;

        // Refresh the value immediately before submission.
        form.addEventListener("submit", function () {
            urlField.value = window.location.href;
        }, true);

        const submitButton = form.querySelector(
            ".s_website_form_send"
        );

        if (submitButton) {
            submitButton.addEventListener("click", function () {
                urlField.value = window.location.href;
            }, true);
        }
    });
});
