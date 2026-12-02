"""Cyber Learning Streak: the browser storage bridge (components/streak_bridge/index.html) run in REAL Chromium.

What this is: the actual index.html is served over HTTP inside an iframe, and a small host page plays Streamlit's side
of the component protocol (componentReady / render / setComponentValue / setFrameHeight). It exercises the real
localStorage, the real Intl timezone detection and the real message passing.

What this is NOT: a running Streamlit server. Streamlit is not installed in the test environment, so how Streamlit's own
iframe, rerun scheduling and widget state treat this component is NOT covered here (see PHASE8_PROGRESS.md).
Skipped automatically when Playwright or Chromium is unavailable.
"""

import functools
import http.server
import json
import shutil
import socketserver
import tempfile
import threading
import unittest
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except Exception:  # noqa: BLE001
    sync_playwright = None

ROOT = Path(__file__).resolve().parent.parent
BRIDGE = ROOT / "components" / "streak_bridge" / "index.html"
KEY = "cybershield_streak_v1"
KOLKATA = ("Asia/Kolkata", "Asia/Calcutta")      # Chromium reports the legacy alias for the same zone

HOST_PAGE = """<!DOCTYPE html><html><body><iframe id="f" src="/bridge/index.html"></iframe>
<script>
window.__messages = [];
var frame = document.getElementById("f");
window.sendRender = function (args) {
  frame.contentWindow.postMessage({type: "streamlit:render", args: args, disabled: false, theme: {}}, "*");
};
window.addEventListener("message", function (e) {
  if (e.source === frame.contentWindow && e.data && e.data.isStreamlitMessage) {
    window.__messages.push(e.data);
    if (e.data.type === "streamlit:componentReady") { window.sendRender({write: null}); }
  }
});
</script></body></html>"""


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@unittest.skipIf(sync_playwright is None, "Playwright is not installed")
class BridgeBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="streak_bridge_"))
        (cls.tmp / "bridge").mkdir()
        shutil.copy(BRIDGE, cls.tmp / "bridge" / "index.html")
        (cls.tmp / "host.html").write_text(HOST_PAGE, encoding="utf-8")
        handler = functools.partial(_Quiet, directory=str(cls.tmp))
        cls.server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
        cls.server.daemon_threads = True
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}/host.html"
        try:
            cls.pw = sync_playwright().start()
            cls.browser = cls.pw.chromium.launch()
        except Exception as exc:  # noqa: BLE001
            cls.server.shutdown()
            raise unittest.SkipTest(f"Chromium unavailable: {exc}")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    # --- helpers
    def open(self, timezone_id="Asia/Kolkata", init_script=None, context=None):
        ctx = context or self.browser.new_context(timezone_id=timezone_id)
        if context is None:
            self.addCleanup(ctx.close)
        if init_script:
            ctx.add_init_script(init_script)
        page = ctx.new_page()
        page.errors, page.requests = [], []
        page.on("pageerror", lambda e: page.errors.append(str(e)))
        page.on("request", lambda r: page.requests.append(r.url))
        page.goto(self.url)
        page.wait_for_function("window.__messages.some(m => m.type === 'streamlit:setComponentValue')")
        return page, ctx

    def values(self, page):
        return page.evaluate("window.__messages.filter(m => m.type === 'streamlit:setComponentValue').map(m => m.value)")

    def render(self, page, args):
        n = len(self.values(page))
        page.evaluate("a => window.sendRender(a)", args)
        page.wait_for_timeout(150)
        return len(self.values(page)) - n

    def stored(self, page):
        raw = page.evaluate("k => window.localStorage.getItem(k)", KEY)
        return json.loads(raw) if raw else None

    # --- protocol, timezone, first report
    def test_component_speaks_the_streamlit_protocol_and_reports_once(self):
        page, _ = self.open()
        types = [m["type"] for m in page.evaluate("window.__messages")]
        self.assertEqual(types[0], "streamlit:componentReady")
        self.assertIn("streamlit:setFrameHeight", types)
        ready = page.evaluate("window.__messages[0]")
        self.assertEqual(ready.get("apiVersion"), 1)
        self.assertTrue(ready.get("isStreamlitMessage"))
        vals = self.values(page)
        self.assertEqual(len(vals), 1)
        self.assertIn(vals[0]["tz"], KOLKATA)
        self.assertEqual({k: v for k, v in vals[0].items() if k != "tz"}, {"v": 1, "days": [], "storage": "available"})
        self.assertEqual(page.errors, [])

    def test_browser_timezone_is_detected(self):
        for tz in ("Asia/Kolkata", "America/New_York", "Pacific/Auckland", "Europe/London", "UTC"):
            page, ctx = self.open(timezone_id=tz)
            got = self.values(page)[0]["tz"]
            self.assertIn(got, KOLKATA if tz == "Asia/Kolkata" else (tz,), tz)
            ctx.close()

    # --- write, persistence, duplicates
    def test_write_persists_across_a_page_refresh(self):
        page, ctx = self.open()
        self.render(page, {"write": ["2026-12-01", "2026-11-30"]})
        self.assertEqual(self.stored(page), {"v": 1, "days": ["2026-11-30", "2026-12-01"]})
        page.reload()
        page.wait_for_function("window.__messages.some(m => m.type === 'streamlit:setComponentValue')")
        self.assertEqual(self.values(page)[0]["days"], ["2026-11-30", "2026-12-01"])         # survived the refresh
        page2 = ctx.new_page()                                                                  # a new tab, same browser
        page2.goto(self.url)
        page2.wait_for_function("window.__messages.some(m => m.type === 'streamlit:setComponentValue')")
        self.assertEqual(self.values(page2)[0]["days"], ["2026-11-30", "2026-12-01"])

    def test_duplicate_dates_are_never_stored_twice(self):
        page, _ = self.open()
        self.render(page, {"write": ["2026-12-01", "2026-12-01", "2026-11-30", "2026-11-30"]})
        self.render(page, {"write": ["2026-12-01"]})
        self.render(page, {"write": ["2026-12-01", "2026-11-30"]})
        self.assertEqual(self.stored(page)["days"], ["2026-11-30", "2026-12-01"])

    def test_write_only_adds_and_never_removes_existing_dates(self):
        page, _ = self.open()
        self.render(page, {"write": ["2026-11-01"]})
        self.render(page, {"write": ["2026-12-01"]})
        self.assertEqual(self.stored(page)["days"], ["2026-11-01", "2026-12-01"])

    def test_only_valid_iso_dates_are_accepted(self):
        page, _ = self.open()
        junk = ["2026-02-30", "abc", "2026-12-01", 123, None, "2026-12-1", "2026-13-01", "<script>", {"a": 1}, "2026-12-01T10:00:00"]
        self.render(page, {"write": junk})
        self.assertEqual(self.stored(page)["days"], ["2026-12-01"])

    def test_storage_is_capped_at_400_days(self):
        page, _ = self.open()
        days = [f"{2025 + (i // 365)}-{((i % 365) // 31) + 1:02d}-{(i % 28) + 1:02d}" for i in range(1000)]
        self.render(page, {"write": days})
        self.assertLessEqual(len(self.stored(page)["days"]), 400)

    # --- privacy
    def test_only_the_dedicated_key_holds_only_dates_and_no_network_is_used(self):
        page, _ = self.open()
        self.render(page, {"write": ["2026-12-01"], "message": "secret prompt", "url": "http://evil.example"})
        self.assertEqual(page.evaluate("Object.keys(window.localStorage)"), [KEY])             # probe key removed again
        data = self.stored(page)
        self.assertEqual(set(data), {"v", "days"})
        self.assertTrue(all(isinstance(d, str) and len(d) == 10 for d in data["days"]))
        self.assertNotIn("secret", json.dumps(data))
        base = self.url.rsplit("/", 1)[0]
        self.assertTrue(all(u.startswith(base) for u in page.requests), page.requests)         # no outside requests
        self.assertEqual(page.errors, [])

    def test_reports_never_contain_anything_but_days_tz_storage_version(self):
        page, _ = self.open()
        self.render(page, {"write": ["2026-12-01"]})
        for v in self.values(page):
            self.assertEqual(set(v), {"v", "days", "tz", "storage"})

    def test_messages_not_from_the_parent_window_are_ignored(self):
        page, _ = self.open()
        page.evaluate("""() => { const w = document.getElementById('f').contentWindow;
            w.eval("window.postMessage({type:'streamlit:render', args:{write:['2026-01-01']}}, '*')"); }""")
        page.wait_for_timeout(200)
        self.assertIsNone(self.stored(page))

    # --- bad storage
    def test_corrupted_storage_is_handled_and_repaired_on_the_next_write(self):
        for bad in ("{not json", "null", "[]", '{"v":2,"days":["2026-12-01"]}', '{"v":1,"days":"2026-12-01"}',
                    '{"v":1,"days":["bad",5,null,"2026-12-01","2026-12-01"]}', "x" * 50000):
            page, ctx = self.open(init_script=f"try {{ if (!window.localStorage.getItem('{KEY}')) "
                                              f"window.localStorage.setItem('{KEY}', {json.dumps(bad)}); }} catch (e) {{}}")
            report = self.values(page)[0]
            self.assertEqual(report["storage"], "available", bad[:30])
            self.assertIn(report["days"], ([], ["2026-12-01"]), bad[:30])                      # junk dropped, valid kept
            self.assertEqual(page.errors, [], bad[:30])
            self.render(page, {"write": ["2026-12-02"]})
            self.assertEqual(self.stored(page)["v"], 1)
            self.assertIn("2026-12-02", self.stored(page)["days"])
            ctx.close()

    def test_disabled_local_storage_is_reported_and_does_not_crash(self):
        blocked = "Object.defineProperty(window, 'localStorage', {get() { throw new DOMException('denied', 'SecurityError'); }});"
        page, _ = self.open(init_script=blocked)
        first = self.values(page)[0]
        self.assertIn(first["tz"], KOLKATA)
        self.assertEqual((first["days"], first["storage"]), ([], "unavailable"))
        self.render(page, {"write": ["2026-12-01"]})                                           # attempted write: still no crash
        self.assertEqual(self.values(page)[-1]["storage"], "unavailable")
        self.assertEqual(self.values(page)[-1]["days"], [])                                    # nothing invented
        self.assertEqual(page.errors, [])

    def test_failed_write_is_reported_as_an_error_not_as_saved(self):
        quota = ("const o = Storage.prototype.setItem; Storage.prototype.setItem = function (k, v) {"
                 f" if (k === '{KEY}') {{ throw new DOMException('full', 'QuotaExceededError'); }} return o.call(this, k, v); }};")
        page, _ = self.open(init_script=quota)
        self.assertEqual(self.values(page)[0]["storage"], "available")                         # the probe works
        self.render(page, {"write": ["2026-12-01"]})
        last = self.values(page)[-1]
        self.assertEqual((last["storage"], last["days"]), ("error", []))
        self.assertEqual(page.errors, [])

    # --- rerun-loop protection
    def test_repeated_renders_with_the_same_arguments_send_nothing_more(self):
        page, _ = self.open()
        for _ in range(6):
            self.assertEqual(self.render(page, {"write": None}), 0)
        self.assertEqual(len(self.values(page)), 1)

    def test_a_normal_write_does_not_echo_back_so_streamlit_does_not_rerun(self):
        page, _ = self.open()
        self.assertEqual(self.render(page, {"write": ["2026-12-01"]}), 0)
        self.assertEqual(self.render(page, {"write": ["2026-12-01"]}), 0)
        self.assertEqual(self.render(page, {"write": ["2026-12-01", "2026-12-02"]}), 0)
        self.assertEqual(len(self.values(page)), 1)

    def test_when_storage_holds_extra_days_the_app_is_told_exactly_once(self):
        page, _ = self.open()
        self.render(page, {"write": ["2026-11-01"]})
        page.evaluate("k => window.localStorage.setItem(k, JSON.stringify({v: 1, days: ['2026-10-01', '2026-11-01']}))", KEY)
        self.assertEqual(self.render(page, {"write": ["2026-12-01"]}), 1)                      # superset: one report
        self.assertEqual(self.values(page)[-1]["days"], ["2026-10-01", "2026-11-01", "2026-12-01"])
        self.assertEqual(self.render(page, {"write": ["2026-12-01"]}), 0)                      # then stable

    def test_a_timezone_change_is_reported_once(self):
        page, ctx = self.open(timezone_id="Asia/Kolkata")
        self.assertEqual(len(self.values(page)), 1)
        self.assertEqual(self.render(page, {"write": None}), 0)


if __name__ == "__main__":
    unittest.main()
