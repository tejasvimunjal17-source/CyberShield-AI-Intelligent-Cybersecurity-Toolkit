"""Cyber Learning Streak: the indicator and popup CSS rendered in REAL Chromium at phone, tablet and desktop widths.

Honest scope: the REAL CSS (components.streak_ui._CSS) and the REAL HTML builders (hero_html, week_html) are loaded into a
surrogate page that imitates the pieces around them (the top-left shield button, the bottom-right CyberGuide panel, page
content, and the dialog box). It is NOT the Streamlit-rendered DOM, so Streamlit's own wrappers, dialog chrome and element
spacing are not covered. Skipped automatically when Playwright or Chromium is unavailable.
"""

import importlib
import sys
import unittest
from datetime import date, timedelta
from unittest import mock

import numpy  # noqa: F401  (import before the harness patches sys.modules)

from streak import calc
from tests.fake_streamlit import FakeStreamlit

try:
    from playwright.sync_api import sync_playwright
except Exception:  # noqa: BLE001
    sync_playwright = None

ui = None
VIEWPORTS = {"phone_320": (320, 640), "phone_390": (390, 844), "tablet_768": (768, 1024), "desktop_1280": (1280, 800)}


def setUpModule():
    global ui
    with mock.patch.dict(sys.modules, {"streamlit": FakeStreamlit().st}):
        ui = importlib.import_module("components.streak_ui")


def surrogate_page():
    today = date(2026, 12, 3)                                           # a Thursday: completed, missed, today and future all appear
    week = calc.week_status({date(2026, 11, 30), date(2026, 12, 1), today}, today)
    week2 = calc.week_status({date(2026, 12, 2)}, today)                 # same Thursday, but nothing done yet today
    snap = {"current_streak": 128}
    return f"""<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>
 :root {{ color-scheme: dark; }} * {{ box-sizing: border-box; }}
 body {{ margin: 0; background: #0B1628; color: #E6EEF8; font-family: sans-serif; }}
 .content {{ padding: 64px 16px 400px; max-width: 1100px; margin: 0 auto; }}
 .shield {{ position: fixed; top: 10px; left: 12px; width: 44px; height: 44px; z-index: 1000000; background: #123; }}
 .guide {{ position: fixed; bottom: 18px; right: 18px; width: min(390px, calc(100vw - 24px)); height: 60px; z-index: 999; background: #234; }}
 .dialog {{ width: min(calc(100vw - 48px), 500px); margin: 80px auto; padding: 16px 24px; background: #111; border-radius: 12px; }}
 .st-key-cs_streak button {{ font: inherit; cursor: pointer; }}
</style>{ui._CSS}</head><body>
<div class="shield" id="shield"></div>
<div class="st-key-cs_streak" id="indicator"><div class="st-key-cs_streak_btn"><button id="btn">🔥 {snap['current_streak']}</button></div></div>
<div class="st-key-cs_streak_bridge" id="bridge"><iframe style="height:0;width:0"></iframe></div>
<div class="content"><h1 id="first">Page heading</h1><p>content</p></div>
<div class="guide" id="guide"></div>
<div class="dialog" id="dialog">{ui.hero_html(snap)}{ui.week_html(week)}</div>
<div class="dialog" id="dialog2">{ui.week_html(week2)}</div>
</body></html>"""


def rect(page, sel):
    return page.evaluate("s => { const r = document.querySelector(s).getBoundingClientRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height}; }", sel)


def overlap(a, b):
    return not (a["r"] <= b["l"] or b["r"] <= a["l"] or a["b"] <= b["t"] or b["b"] <= a["t"])


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class StreakLayoutBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.pw = sync_playwright().start()
            cls.browser = cls.pw.chromium.launch()
        except Exception as exc:  # noqa: BLE001
            raise unittest.SkipTest(f"Chromium unavailable: {exc}")
        cls.html = surrogate_page()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def load(self, name):
        w, h = VIEWPORTS[name]
        page = self.browser.new_page(viewport={"width": w, "height": h})
        self.addCleanup(page.close)
        page.set_content(self.html)
        return page, w, h

    def test_indicator_is_top_right_small_and_clear_of_shield_content_and_guide(self):
        for name in VIEWPORTS:
            page, w, h = self.load(name)
            ind, shield, guide, first = (rect(page, s) for s in ("#indicator", "#shield", "#guide", "#first"))
            self.assertEqual(page.evaluate("getComputedStyle(document.querySelector('#indicator')).position"), "fixed", name)
            self.assertLessEqual(ind["r"], w - 11, name)                          # inside the right edge
            self.assertGreaterEqual(ind["t"], 9, name)
            self.assertGreater(ind["l"], w / 2, f"{name}: right half of the screen")
            self.assertLessEqual(ind["h"], 40, name)                              # compact
            self.assertLessEqual(ind["w"], 120, name)
            self.assertFalse(overlap(ind, shield), f"{name}: overlaps the shield button")
            self.assertFalse(overlap(ind, guide), f"{name}: overlaps the CyberGuide panel")
            self.assertLessEqual(ind["b"], first["t"], f"{name}: overlaps the page content")

    def test_indicator_stays_put_when_scrolling(self):
        page, w, h = self.load("phone_390")
        before = rect(page, "#indicator")
        page.evaluate("window.scrollTo(0, 300)")
        self.assertEqual(rect(page, "#indicator"), before)

    def test_indicator_has_no_horizontal_overflow_even_with_a_long_streak(self):
        for name in VIEWPORTS:
            page, w, h = self.load(name)
            self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"), w, name)

    def test_week_row_fits_and_shows_seven_days_at_every_width(self):
        for name in VIEWPORTS:
            page, w, h = self.load(name)
            rows = page.evaluate("""() => [...document.querySelectorAll('.cs-streak-week')].map(r =>
               ({sw: r.scrollWidth, cw: r.clientWidth, n: r.children.length}))""")
            for row in rows:
                self.assertEqual(row["n"], 7, name)
                self.assertLessEqual(row["sw"], row["cw"], f"{name}: week row overflows")
            dots = page.evaluate("[...document.querySelectorAll('.cs-streak-dot')].map(d => d.getBoundingClientRect().width)")
            self.assertTrue(all(24 <= d <= 31 for d in dots), (name, dots))
            labels = page.evaluate("[...document.querySelectorAll('#dialog .cs-streak-day-label')].map(e => e.textContent)")
            self.assertEqual(labels, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
            for sel in (".cs-streak-count", ".cs-streak-week"):
                r = rect(page, sel)
                self.assertGreaterEqual(r["l"], 0, name)
                self.assertLessEqual(r["r"], w, name)

    def test_the_five_day_states_look_different(self):
        page, _, _ = self.load("desktop_1280")
        styles = page.evaluate("""() => { const out = {};
          for (const c of ['completed', 'today_active', 'today_inactive', 'missed', 'future']) {
            const d = document.querySelector('.is-' + c + ' .cs-streak-dot'); const s = getComputedStyle(d);
            out[c] = [s.backgroundImage, s.backgroundColor, s.borderTopWidth, s.borderTopStyle, s.borderTopColor, s.boxShadow, s.opacity].join('|'); }
          return out; }""")
        self.assertEqual(set(styles), {"completed", "today_active", "today_inactive", "missed", "future"})
        self.assertEqual(len(set(styles.values())), 5, styles)                      # five distinct visual treatments
        self.assertIn("gradient", styles["completed"])
        self.assertIn("gradient", styles["today_active"])
        self.assertIn("dashed", styles["future"])
        self.assertNotIn("gradient", styles["missed"])
        self.assertNotIn("gradient", styles["future"])
        self.assertNotIn("gradient", styles["today_inactive"])
        self.assertNotEqual(styles["completed"], styles["today_active"])            # today stands out from other done days

    def test_week_marks_follow_the_real_states(self):
        page, _, _ = self.load("desktop_1280")
        marks = page.evaluate("[...document.querySelectorAll('#dialog .cs-streak-day')].map(d => [d.className.split(' ')[1], d.querySelector('.cs-streak-dot').textContent])")
        self.assertEqual(marks, [["is-completed", "✓"], ["is-completed", "✓"], ["is-missed", "–"], ["is-today_active", "✓"],
                                 ["is-future", ""], ["is-future", ""], ["is-future", ""]])

    def test_hidden_bridge_box_takes_no_space_and_blocks_nothing(self):
        for name in ("phone_390", "desktop_1280"):
            page, w, h = self.load(name)
            r = rect(page, "#bridge")
            self.assertLessEqual(r["w"], 1.5, name)
            self.assertLessEqual(r["h"], 1.5, name)
            self.assertEqual(page.evaluate("getComputedStyle(document.querySelector('#bridge')).pointerEvents"), "none")

    def test_text_is_readable(self):
        page, _, _ = self.load("phone_320")
        sizes = page.evaluate("""() => ({count: parseFloat(getComputedStyle(document.querySelector('.cs-streak-count')).fontSize),
            label: parseFloat(getComputedStyle(document.querySelector('.cs-streak-day-label')).fontSize),
            btn: parseFloat(getComputedStyle(document.querySelector('#btn')).fontSize)})""")
        self.assertGreaterEqual(sizes["count"], 40)
        self.assertGreaterEqual(sizes["label"], 11)
        self.assertGreaterEqual(sizes["btn"], 14)

    def test_hit_target_of_the_indicator_is_tappable(self):
        page, _, _ = self.load("phone_390")
        r = rect(page, "#btn")
        self.assertGreaterEqual(r["h"], 32)
        self.assertGreaterEqual(r["w"], 40)


if __name__ == "__main__":
    unittest.main()
