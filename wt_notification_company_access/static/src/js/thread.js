/** @odoo-module **/

import {Thread} from "@mail/core/common/thread_model";
import {patch} from "@web/core/utils/patch";
import {rpc} from "@web/core/network/rpc";

patch(Thread.prototype, {
    /** @override */
    async open(options) {
        console.log("[WT] Thread.open called", this.model, this.id);

        if (this.id && Number.isInteger(this.id) && this.model) {
            const cids = document.cookie.split(';')
                .find(c => c.trim().startsWith('cids='));
            const activeCompanyIds = cids
                ? cids.split('=')[1].split('-').map(Number)
                : [];
            console.log("[WT] activeCompanyIds from cookie:", activeCompanyIds);

            let lastMessage = false;
            if (this.newestPersistentOfAllMessage) {
                lastMessage = this.newestPersistentOfAllMessage.id;
            }

            let result;
            try {
                result = await rpc("/get/model/comapany", {
                    model: this.model,
                    thread_id: this.id,
                    lastMessage: lastMessage,
                    activeCompanyIds: activeCompanyIds,
                });
                console.log("[WT] RPC result:", result);
            } catch (error) {
                console.warn("[WT] RPC failed, allowing open:", error);
                result = {allow: true};
            }

            if (result && !result.allow) {
                if (result.company_id) {
                    alert("You are not allowed to open '" + result.company_id + "' notification!!");
                } else {
                    alert("You are not allowed to open this notification!!");
                }
                return false;
            }
        }

        return super.open(options);
    }
});