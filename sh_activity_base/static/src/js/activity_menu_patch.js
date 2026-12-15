/** @odoo-module **/

import { ActivityMenu } from "@mail/core/web/activity_menu";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";

patch(ActivityMenu.prototype, {
    setup() {
        super.setup(...arguments);
        this.notificationService = useService("notification");
    },

    /**
     * Returns the list of currently active company IDs from the session/cookie.
     * Odoo stores active companies in the URL hash or session as `cids`.
     */
    _getActiveCompanyIds() {
        // Parse active company IDs from the URL hash (Odoo 19 standard)
        const hash = window.location.hash;
        const match = hash.match(/cids=([^&]*)/);
        if (match) {
            return match[1].split('-').map(Number).filter(Boolean);
        }
        // Fallback: try session
        if (odoo && odoo.user_companies && odoo.user_companies.current_company) {
            return [odoo.user_companies.current_company[0]];
        }
        return [];
    },

    openActivityGroup(group, filter = "all", newWindow) {
        const companyId = group.company_id;

        // Only block if a company is set and it's NOT in the active companies
        if (companyId) {
            const activeCompanyIds = this._getActiveCompanyIds();
            if (activeCompanyIds.length > 0 && !activeCompanyIds.includes(companyId)) {
                const companyName = group.company_name || _t("another company");
                this.notificationService.add(
                    _t(
                        'This notification belongs to company "%s". Please switch to that company first before opening it.',
                        companyName
                    ),
                    {
                        title: _t("Wrong Company"),
                        type: "warning",
                        sticky: false,
                    }
                );
                return; // Block navigation — no company switch happens
            }
        }

        // Company matches or no company filter — proceed normally
        return super.openActivityGroup(group, filter, newWindow);
    },
});