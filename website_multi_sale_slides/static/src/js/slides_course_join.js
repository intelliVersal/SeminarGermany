/** @odoo-module **/

import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";
import { rpc } from "@web/core/network/rpc";

function escapeHtml(str) {
    return (str || "").replace(/[&<>"']/g, (c) => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    }[c]));
}

class BuyCourseMultiWidget extends Interaction {
    static selector = ".oe_website_sale";

    start() {
        this.addListener(this.el, "click", this._onClickAddToCart.bind(this));
    }

    _onClickAddToCart(ev) {
        const btn = ev.target.closest(".js_learning_add_to_cart");
        if (!btn) return;

        ev.preventDefault();
        ev.stopPropagation();
        this._openQuantityDialog();
    }

    _openQuantityDialog() {
        const triggerBtn = document.getElementById("buy_course_dialog_trigger");
        if (!triggerBtn) return;
        triggerBtn.click();

        const oldBtn = document.getElementById("confirm_quantity");
        if (!oldBtn) return;
        const newBtn = oldBtn.cloneNode(true);
        oldBtn.replaceWith(newBtn);

        newBtn.addEventListener("click", () => {
            const qty = parseInt(document.getElementById("quantity_input").value, 10);
            if (qty > 0) {
                const closeBtn = document.getElementById("buy_course_dialog_close");
                if (closeBtn) closeBtn.click();
                this._openAddToCartDialog(qty);
            }
        });
    }

    _openAddToCartDialog(qty) {
        const form = document.getElementById("buy_course_form");

        // Values used to pre-fill the first participant (the logged-in customer's own info)
        const userName = form ? form.dataset.userName || "" : "";
        const userEmail = form ? form.dataset.userEmail || "" : "";

        // Build participant input rows
        let additionalFields = "";
        for (let i = 0; i < qty; i++) {
            const nameVal = i === 0 ? escapeHtml(userName) : "";
            const emailVal = i === 0 ? escapeHtml(userEmail) : "";
            additionalFields += `
                <div class="form-group mb-3">
                    <h6>${_t("Participant")} ${i + 1}:</h6>
                    <div class="row g-2">
                        <div class="col-md-6">
                            <label for="name_${i}" class="form-label">${_t("Name:")}</label>
                            <input type="text" class="form-control"
                                   id="name_${i}" name="name_${i}" value="${nameVal}" required />
                        </div>
                        <div class="col-md-6">
                            <label for="email_${i}" class="form-label">${_t("Email:")}</label>
                            <input type="email" class="form-control"
                                   id="email_${i}" name="email_${i}" value="${emailVal}" required />
                        </div>
                        <div class="col-md-12 offset-md-12">
                            <label for="email_confirm_${i}" class="form-label">${_t("Confirm Email:")}</label>
                            <input type="email" class="form-control js_email_confirm"
                                   id="email_confirm_${i}" name="email_confirm_${i}"
                                   data-confirm-target="email_${i}"
                                   value="${emailVal}" required />
                            <div class="invalid-feedback js_email_mismatch_msg" style="display:none;">
                                ${_t("The email addresses do not match.")}
                            </div>
                        </div>
                    </div>
                </div>`;
        }

        const fieldsContainer = document.getElementById("additional_fields");
        if (fieldsContainer) fieldsContainer.innerHTML = additionalFields;

        // Sync the quantity hidden field
        const addQtyInput = document.querySelector("input.add_qty");
        if (addQtyInput) addQtyInput.value = qty;

        // Open the members modal
        const triggerBtn = document.getElementById("buy_course_add_to_cart_dialog_trigger");
        if (triggerBtn) triggerBtn.click();

        this._wireEmailConfirmValidation();
        this._wireFormSubmitGuard();
        this._wireBackButton();
        this._wireAddToCartButton();
        this._wireBuyNowButton();
    }

    /**
     * Live feedback: mark the "Confirm Email" field invalid as soon as it
     * no longer matches its corresponding "Email" field.
     */
    _wireEmailConfirmValidation() {
        const confirmInputs = document.querySelectorAll(".js_email_confirm");
        confirmInputs.forEach((input) => {
            const targetId = input.dataset.confirmTarget;
            const check = () => {
                const target = document.getElementById(targetId);
                const feedback = input.parentElement.querySelector(".js_email_mismatch_msg");
                const mismatch = target && input.value && target.value !== input.value;
                input.classList.toggle("is-invalid", !!mismatch);
                if (feedback) feedback.style.display = mismatch ? "block" : "none";
            };
            input.addEventListener("input", check);
            const target = document.getElementById(targetId);
            if (target) target.addEventListener("input", check);
        });
    }

    /**
     * Returns true if every participant's "Email" and "Confirm Email"
     * fields match. Shows/keeps the mismatch message visible otherwise.
     */
    _emailsMatch() {
        let allMatch = true;
        document.querySelectorAll(".js_email_confirm").forEach((input) => {
            const target = document.getElementById(input.dataset.confirmTarget);
            const feedback = input.parentElement.querySelector(".js_email_mismatch_msg");
            const mismatch = target && target.value !== input.value;
            input.classList.toggle("is-invalid", !!mismatch);
            if (feedback) feedback.style.display = mismatch ? "block" : "none";
            if (mismatch) allMatch = false;
        });
        return allMatch;
    }

    /**
     * Enter-key safety net: with no <button type="submit"> left in this form
     * (both Add to Cart and Buy Now are type="button"), most browsers won't
     * auto-submit on Enter — but if one does, route it through the same
     * _submitCart() path instead of letting the browser POST natively to the
     * form's `action` (a dead route in this Odoo version).
     */
    _wireFormSubmitGuard() {
        const form = document.getElementById("buy_course_form");
        if (!form || form.dataset.guardWired) return;
        form.dataset.guardWired = "1";
        form.addEventListener("submit", (ev) => {
            ev.preventDefault();
            ev.stopImmediatePropagation();
            if (form.checkValidity() && this._emailsMatch()) {
                this._submitCart(false);
            } else {
                form.reportValidity();
            }
        }, true);
    }

    /**
     * "Back" — go back to the quantity modal (Step 1) without losing the
     * previously entered quantity.
     */
    _wireBackButton() {
        const backBtn = document.getElementById("buy_course_back_btn");
        if (!backBtn || backBtn.dataset.wired) return;
        backBtn.dataset.wired = "1";
        backBtn.addEventListener("click", () => {
            const closeBtn = document.getElementById("buy_course_add_to_cart_dialog_close");
            if (closeBtn) closeBtn.click();
            const triggerBtn = document.getElementById("buy_course_dialog_trigger");
            if (triggerBtn) triggerBtn.click();
        });
    }

    /**
     * Reads channel_id + every name_N/email_N field currently in the
     * participant form, and returns them as:
     *   { channelId: <int>, members: [{name, email}, ...] }
     * `members` is ordered by index (0, 1, 2, ...) and used both as a
     * fallback on the /shop/cart/add call itself, and — more importantly —
     * as the payload for the dedicated /shop/cart/members call right after
     * (see _submitCart). email_confirm_N is client-side-only validation and
     * is deliberately excluded.
     */
    _readParticipantData(form) {
        const raw = {};
        new FormData(form).forEach((value, key) => {
            if (key === "channel_id" || key.startsWith("name_") || key.startsWith("email_")) {
                if (!key.startsWith("email_confirm_")) {
                    raw[key] = value;
                }
            }
        });

        const indices = new Set();
        Object.keys(raw).forEach((key) => {
            if (key.startsWith("name_")) indices.add(key.slice("name_".length));
        });

        const members = Array.from(indices)
            .sort((a, b) => parseInt(a, 10) - parseInt(b, 10))
            .map((i) => ({
                name: (raw[`name_${i}`] || "").trim(),
                email: (raw[`email_${i}`] || "").trim(),
            }))
            .filter((m) => m.name || m.email);

        return {
            channelId: parseInt(raw.channel_id, 10) || 0,
            members: members,
            extraFields: raw, // kept for the /shop/cart/add call, see below
        };
    }

    /**
     * Shared submit logic for both "Add to Cart" and "Buy Now".
     *
     * Two things happen here, deliberately kept independent of each other:
     *
     *  1. cartService.add() — adds the product to the cart at the right
     *     quantity, going through Odoo's own cart pipeline. Participant
     *     fields are still forwarded here too (belt-and-braces), but this
     *     pipeline has several internal layers (quantity validation, line
     *     matching, price/discount recompute) where custom kwargs have
     *     historically not reliably survived end-to-end.
     *
     *  2. A direct call to our own /shop/cart/members endpoint, immediately
     *     after step 1 succeeds. This does ONE simple, explicit write of
     *     channel + members onto the line that was just created — completely
     *     decoupled from Odoo's cart internals, so it works regardless of
     *     whatever happens in step 1's pipeline. This is the one that
     *     actually needs to succeed for enrollment to work correctly.
     */
    async _submitCart(isBuyNow) {
        // Hard guard: window-scoped (not instance-scoped) so it holds even if
        // the Interaction framework ends up instantiating this widget more
        // than once on the same page.
        if (window.__buyCourseMultiSubmitInFlight) return;
        window.__buyCourseMultiSubmitInFlight = true;

        const form = document.getElementById("buy_course_form");
        if (!form) {
            window.__buyCourseMultiSubmitInFlight = false;
            return;
        }
        if (!form.checkValidity() || !this._emailsMatch()) {
            form.reportValidity();
            window.__buyCourseMultiSubmitInFlight = false;
            return;
        }

        const cartService = this.services && this.services["cart"];
        if (!cartService) {
            console.error("Cart service unavailable; cannot submit.");
            window.__buyCourseMultiSubmitInFlight = false;
            return;
        }

        const productId = parseInt(
            form.querySelector('input[name="product_id"]')?.value, 10
        );
        const productTemplateId = parseInt(
            form.querySelector('input[name="product_template_id"]')?.value, 10
        );
        const quantity = parseInt(
            form.querySelector("input.add_qty")?.value, 10
        ) || 1;
        const { channelId, members, extraFields } = this._readParticipantData(form);

        const triggerBtnId = isBuyNow ? "buy_course_now_btn" : "add_to_cart";
        const triggerBtn = document.getElementById(triggerBtnId);
        if (triggerBtn) triggerBtn.disabled = true;

        try {
            await cartService.add(
                {
                    productId: productId,
                    productTemplateId: productTemplateId,
                    quantity: quantity,
                    ...extraFields,
                },
                { isBuyNow: isBuyNow, redirectToCart: false }
            );

            // Step 2: explicit, independent attach — this is the call that
            // actually needs to succeed.
            if (channelId && members.length) {
                try {
                    const result = await rpc("/shop/cart/members", {
                        product_id: productId,
                        channel_id: channelId,
                        members: members,
                    });
                    if (!result || !result.success) {
                        console.error(
                            "[BuyCourseMultiWidget] Failed to attach members:", result
                        );
                    }
                } catch (attachError) {
                    console.error(
                        "[BuyCourseMultiWidget] /shop/cart/members call failed:", attachError
                    );
                }
            }

            if (isBuyNow) {
                window.location.href = "/shop/checkout";
                return;
            }
            const closeBtn = document.getElementById("buy_course_add_to_cart_dialog_close");
            if (closeBtn) closeBtn.click();
        } catch (error) {
            console.error("Failed to submit course cart:", error);
        } finally {
            if (triggerBtn) triggerBtn.disabled = false;
            window.__buyCourseMultiSubmitInFlight = false;
        }
    }

    /**
     * "Add to Cart" — same submit path as Buy Now, just without the
     * redirect to checkout afterwards.
     */
    _wireAddToCartButton() {
        const addToCartBtn = document.getElementById("add_to_cart");
        if (!addToCartBtn || addToCartBtn.dataset.wired) return;
        addToCartBtn.dataset.wired = "1";
        addToCartBtn.addEventListener("click", () => {
            if (addToCartBtn.disabled) return;
            this._submitCart(false);
        });
    }

    /**
     * "Buy Now" — validates the form, adds the course to the cart, then
     * redirects straight to checkout instead of staying on the course page.
     */
    _wireBuyNowButton() {
        const buyNowBtn = document.getElementById("buy_course_now_btn");
        if (!buyNowBtn || buyNowBtn.dataset.wired) return;
        buyNowBtn.dataset.wired = "1";
        buyNowBtn.addEventListener("click", () => {
            if (buyNowBtn.disabled) return;
            this._submitCart(true);
        });
    }
}

registry.category("public.interactions").add("BuyCourseMultiWidget", BuyCourseMultiWidget);
