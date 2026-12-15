/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import Fullscreen from "@website_slides/js/slides_course_fullscreen_player";
import { Quiz } from "@website_slides/js/slides_course_quiz";

/**
 * The `Sidebar` widget used internally by the fullscreen player is not
 * exported by website_slides, so it can't be patched directly by class
 * reference. We reach it through the `sidebar` instance that `Fullscreen`
 * creates in its own `init()`, then patch its prototype once.
 *
 * Bug being fixed: `Sidebar.prototype._onClickTab` re-reads
 * `$elem.data('isQuiz')` from the DOM (jQuery auto-casts the "0"/"1"
 * attribute to a Number), then looks up the matching slide with a strict
 * equality (`===`) check against a Boolean stored on the preprocessed slide
 * list. `1 === true` is false, so no slide is found, `slide` is `undefined`,
 * and the handler throws trying to read `slide.id` right before the Quiz
 * widget would have been mounted - leaving the fullscreen content area
 * blank with no visible error.
 */
patch(Fullscreen.prototype, {
    init() {
        const result = super.init(...arguments);
        this._patchSidebarQuizClickFix();
        return result;
    },

    _patchSidebarQuizClickFix() {
        const sidebarProto = Object.getPrototypeOf(this.sidebar);
        // Patch the shared prototype only once, however many Fullscreen
        // instances get created during the page's lifetime.
        if (sidebarProto._wsFullscreenQuizClickFixApplied) {
            return;
        }
        sidebarProto._wsFullscreenQuizClickFixApplied = true;

        const originalOnClickTab = sidebarProto._onClickTab;
        sidebarProto._onClickTab = function (ev) {
            ev.stopPropagation();
            const $elem = $(ev.currentTarget).closest(".o_wslides_fs_sidebar_list_item");
            if ($elem.data("canAccess") !== "True") {
                return;
            }
            // Normalize to a real Boolean the same way `_preprocessSlideData`
            // does for the in-memory slide list, instead of comparing the
            // raw (auto-cast-to-Number) DOM value with strict equality.
            const isQuiz = !!$elem.data("isQuiz");
            const slideID = parseInt($elem.data("id"));
            const slide = this.slideEntries.find(
                (entry) => entry.id === slideID && entry.isQuiz === isQuiz
            );
            if (!slide) {
                // Fall back to original behavior instead of failing silently,
                // in case this ever runs against a slide list shape we don't
                // expect (e.g. a future core change).
                return originalOnClickTab.call(this, ev);
            }
            this._updateSlideEntry(slide);
        };
    },

    /**
     * Second, separate bug covered here:
     *
     * The classic (non-fullscreen) lesson page ALWAYS renders a lesson's
     * attached quiz stacked right below its content, regardless of whether
     * that content (html_content for an "article" type lesson, in
     * particular) is filled in or not - see website_slides'
     * `website_slides.lesson_content_quiz` in
     * `views/website_slides_templates_lesson.xml`.
     *
     * The fullscreen player does NOT do this: it treats "the lesson" and
     * "its attached quiz" as two entirely separate, independently clickable
     * sidebar entries (see the nested `data-is-quiz="1"` sub-item fixed
     * above). Opening the lesson entry itself only ever renders its content
     * - if that content happens to be empty (as it is here: this is an
     * "article" type lesson whose html_content was never filled in, the
     * actual material being the attached quiz instead), fullscreen shows
     * nothing at all, which is exactly the blank screen being reported.
     *
     * Fix: after the base method renders a lesson's own content, if that
     * lesson also has an attached quiz (`hasQuestion`) and we're not
     * already displaying the dedicated quiz entry, mount the Quiz widget
     * underneath it too - matching what the classic page has always shown.
     */
    async _renderSlide() {
        await super._renderSlide(...arguments);

        const slide = this._slideValue;
        if (!slide.hasQuestion || slide.isQuiz || slide.category === "quiz") {
            return;
        }

        const $content = this.$(".o_wslides_fs_content");

        // If the lesson's own content is empty (typically an "article" type
        // lesson whose html_content was never filled in, the actual material
        // being the attached quiz instead), the base method still renders a
        // wrapper div for it (`.o_wslide_fs_article_content`). Since
        // `.o_wslides_fs_content` is a flex row, that now-empty-but-present
        // wrapper sits side by side with the quiz and eats half the screen
        // as blank white space. Drop it when it has no visible content so
        // the quiz can use the full width instead.
        const $articleContent = $content.find(".o_wslide_fs_article_content");
        if ($articleContent.length && !$articleContent.text().trim()) {
            $articleContent.remove();
        }

        if ($content.find(".o_ws_fs_attached_quiz").length) {
            return; // already mounted for this render pass
        }

        const $quizWrapper = $("<div>").addClass(
            "o_ws_fs_attached_quiz bg-white w-100 flex-grow-1 mt-3 p-3"
        );
        $content.append($quizWrapper);
        const quizWidget = new Quiz(this, { ...slide, isQuiz: true }, this.channel);
        await quizWidget.appendTo($quizWrapper);
    },
});
