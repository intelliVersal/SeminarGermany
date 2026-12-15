/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Interaction } from "@web/public/interaction";

/**
 * For surveys explicitly flagged by an admin as "Auto-answer this survey"
 * (SurveySurvey.auto_skip_certification_prompt) - typically a single
 * formality question ("Do you need a certificate?" Yes/No) used only to
 * unlock a course's certification step, not a real test - this silently
 * picks the first available answer and submits the form for the
 * participant, using the exact same click-triggered handlers the survey
 * frontend already listens for (see survey/static/src/interactions/
 * survey_form.js: `input[type='radio']` -> onRadioChoiceClick,
 * `button[type='submit']` -> onSubmit). We never call into survey internals
 * directly, so this stays compatible with however the base module chooses
 * to implement scoring/validation/navigation.
 *
 * A short "please wait" overlay covers the real question while this
 * happens so the participant never actually sees the confusing prompt,
 * with a safety timeout that reveals the real form if, for any reason,
 * the automatic submit didn't get to the "finished" screen in time (e.g. a
 * validation error, a future core change to the form's structure, ...) so
 * nobody ever gets stuck on a blank/frozen page.
 */
export class SurveyAutoSkipCertification extends Interaction {
    static selector = "form.o_survey-fill-form[data-auto-skip-certification='true']";

    setup() {
        this.fallbackTimeoutMs = 6000;
    }

    start() {
        // Only the actual question screen is confusing - leave the initial
        // "Start Certification" screen and the final "done" screen alone.
        if (this.el.dataset.isStartScreen === "true" || this.el.dataset.readonly === "true") {
            return;
        }
        this._showWaitOverlay();
        // Let the base SurveyForm interaction finish wiring up its own
        // listeners on this same tick before we simulate clicks.
        requestAnimationFrame(() => this._autoAnswerAndSubmit());
    }

    _showWaitOverlay() {
        const overlay = document.createElement("div");
        overlay.className = "o_ws_cert_auto_skip_overlay";
        overlay.textContent = this.el.dataset.autoSkipWaitMessage || "Please wait...";
        Object.assign(overlay.style, {
            position: "absolute",
            inset: "0",
            background: "var(--o-survey-background-color, #fff)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: "1.25rem",
            zIndex: 10,
        });
        this.el.style.position = "relative";
        this.el.appendChild(overlay);

        const observer = new MutationObserver(() => {
            if (this.el.querySelector(".o_survey_finished")) {
                overlay.remove();
                observer.disconnect();
                clearTimeout(fallbackTimer);
            }
        });
        observer.observe(this.el, { childList: true, subtree: true });

        // Safety net: never leave a participant staring at our overlay
        // forever if the auto-submit didn't reach the finished screen.
        const fallbackTimer = setTimeout(() => {
            overlay.remove();
            observer.disconnect();
        }, this.fallbackTimeoutMs);
    }

    _autoAnswerAndSubmit() {
        const radio = this.el.querySelector(".o_survey_form_content input[type='radio']");
        if (radio) {
            radio.checked = true;
            radio.dispatchEvent(new Event("click", { bubbles: true }));
        }
        const submitButton = this.el.querySelector("button[type='submit']");
        if (submitButton) {
            submitButton.disabled = false;
            submitButton.classList.remove("disabled");
            submitButton.click();
        }
    }
}

registry
    .category("public.interactions")
    .add("custom_certification_report.survey_auto_skip_certification", SurveyAutoSkipCertification);
