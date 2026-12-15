/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { Form } from "@website/snippets/s_website_form/form";
import { _t } from "@web/core/l10n/translation";

patch(Form.prototype, {
    setup() {
        super.setup(...arguments);
        this._concatPriceToSelect();
    },

    async _concatPriceToSelect() {
        this._showLoadingOverlay();

        const targetFields = {
            "x_studio_drinks_id":       "[('categ_id.name', '=', 'Drinks')]",
            "x_studio_breakfast_id":    "[('categ_id.name', '=', 'Breakfast')]",
            "x_studio_sandwiches_id":   "[('categ_id.name', '=', 'Sandwiches')]",
            "x_studio_lunch_id":        "[('categ_id.name', '=', 'Lunch')]",
            "x_studio_snacks_id":       "[('categ_id.name', '=', 'Snacks')]",
            "x_studio_cake_buffet_id":  "[('categ_id.name', '=', 'Cake Buffet')]",
            "x_studio_room_equipment_ids": "[('categ_id.name', '=', 'Room Equipment')]",
            "x_studio_extras_ids":      "[('categ_id.name', '=', 'Extra')]"
        };

        let fetchedProducts = {};
        try {
            fetchedProducts = await this.services.orm.call(
                "product.product",
                "get_product_ids",
                [targetFields]
            );
        } catch (error) {
            console.error("Failed to fetch products:", error);
            this._hideLoadingOverlay();
            return;
        }

        for (const [fieldName, productIds] of Object.entries(fetchedProducts)) {
            const select = this.el.querySelector(`select[name="${fieldName}"]`);
            if (!select) {
                console.warn(`Select element with name "${fieldName}" not found.`);
                continue;
            }
            select.innerHTML = '';
            const defaultOption = document.createElement("option");
            defaultOption.textContent = _t('Please select');
            defaultOption.value = '';
            defaultOption.selected = true;
            defaultOption.disabled = true;
            select.prepend(defaultOption);
            for (const [productId, productName, list_price] of productIds) {
                const option = document.createElement("option");
                option.value = productId;
                option.textContent = `${productName} (${list_price})`;
                select.appendChild(option);
            }
            select.selectedIndex = 0;
        }

        this._concatPriceToDiv(fetchedProducts);

        const refererURL = this.el.querySelector(`input[name="x_studio_referer"]`);
        if (refererURL) {
            refererURL.value = window.location.href;
            refererURL.parentElement.style.display = 'none';
        }

        this._hideLoadingOverlay();
    },

    _concatPriceToDiv(fetchedProducts) {
        const skimmedFetchedProducts = Object.entries(fetchedProducts).slice(6);
        for (const [fieldName, productIds] of skimmedFetchedProducts) {
            const div = this.el.querySelector(`div[data-name="${fieldName}"]`);
            if (!div) {
                console.error(`Could not find div with data-name="${fieldName}"`);
                continue;
            }
            div.innerHTML = '';
            for (const [productId, productName, list_price] of productIds) {
                div.innerHTML += `
                <div class="checkbox col-12 col-lg-4 col-md-6">
                    <div class="form-check">
                        <input type="checkbox" class="s_website_form_input form-check-input"
                               id="${fieldName}_${productId}"
                               name="${fieldName}"
                               value="${productId}"
                               data-fill-with="undefined"/>
                        <label class="form-check-label s_website_form_check_label"
                               for="${fieldName}_${productId}">
                            ${productName} (${list_price})
                        </label>
                    </div>
                </div>`;
            }
        }
    },

    _showLoadingOverlay() {
        const overlay = document.createElement("div");
        overlay.className = "o_form_loading_overlay";
        overlay.innerHTML = `<div class="spinner">⏳ ${_t("Loading...")}</div>`;
        Object.assign(overlay.style, {
            position: "absolute", top: 0, left: 0, right: 0, bottom: 0,
            background: "rgba(255,255,255,0.7)", zIndex: 9999,
            display: "flex", alignItems: "center", justifyContent: "center",
            fontSize: "20px",
        });
        this.el.style.position = "relative";
        this.el.appendChild(overlay);
        this._loadingOverlay = overlay;
    },

    _hideLoadingOverlay() {
        if (this._loadingOverlay) {
            this._loadingOverlay.remove();
            this._loadingOverlay = null;
        }
    },
});