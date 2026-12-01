"""Phase 7: the Explore page (data, registry, navigation, rendering, images, docs).

Rendering runs against tests/fake_streamlit.py, a stand-in for Streamlit and NOT a browser. It proves control flow and
the HTML that is produced; it does not prove how the page looks.
"""

import importlib
import sys
import unittest
from pathlib import Path
from unittest import mock

import numpy  # noqa: F401  (import before the harness patches sys.modules, so this module also runs alone)

import app_registry as reg
from components import nav_state
from content import explore_projects as data
from tests.fake_streamlit import FakeStreamlit

ROOT = Path(__file__).resolve().parent.parent

explore = None   # views.explore, imported in setUpModule against the stand-in Streamlit


def setUpModule():
    global explore
    with mock.patch.dict(sys.modules, {"streamlit": FakeStreamlit().st}):   # restores sys.modules on exit
        explore = importlib.import_module("views.explore")

EXPECTED = (
    ("LearnMate AI – Personalized Career Learning Pathway Agent",
     "https://learnmate-ai-personalized-career-learning-pathway-agent.streamlit.app/", "learnmate_ai.jpg"),
    ("LearnMate Analytics AI",
     "https://learnmate-analytics-ai-student-employability.streamlit.app/", "learnmate_analytics_ai.jpg"),
    ("Sahay AI – Your AI Companion for Student Wellbeing",
     "https://sahay-ai-ai-companion-for-student-wellbeing.streamlit.app/", "sahay_ai.jpg"),
)


class DataTests(unittest.TestCase):
    def test_exactly_the_three_approved_projects_in_order(self):
        self.assertEqual(tuple((p.name, p.url, p.image) for p in data.PROJECTS), EXPECTED)

    def test_keys_names_urls_are_unique_and_https(self):
        for field in ("key", "name", "url", "image"):
            values = [getattr(p, field) for p in data.PROJECTS]
            self.assertEqual(len(values), len(set(values)), field)
        for p in data.PROJECTS:
            self.assertTrue(p.url.startswith("https://") and p.url.endswith("/"), p.url)

    def test_cybershield_is_not_showcased(self):
        for p in data.PROJECTS:
            self.assertNotIn("cybershield", (p.key + p.name + p.url + p.image).lower())

    def test_descriptions_are_complete_and_verbatim(self):
        sahay = data.PROJECTS[2].description
        self.assertEqual(len(sahay.split()), 51)
        self.assertTrue(sahay.startswith("Sahay AI is an AI-powered student wellbeing companion"))
        self.assertTrue(sahay.endswith("It does not provide clinical or medical diagnosis or treatment."))
        self.assertTrue(data.PROJECTS[0].description.endswith("in a polished, responsive Streamlit experience."))
        self.assertTrue(data.PROJECTS[1].description.endswith("for informed decision-making."))

    def test_button_label(self):
        self.assertEqual(data.BUTTON_LABEL, "Explore Project →")


class ImageTests(unittest.TestCase):
    def test_images_exist_are_jpeg_and_use_relative_paths(self):
        self.assertFalse(Path(data.IMAGE_DIR).is_absolute())
        for p in data.PROJECTS:
            self.assertEqual(Path(p.image).name, p.image)          # file name only, no path or URL
            path = ROOT / data.IMAGE_DIR / p.image
            self.assertTrue(path.is_file(), path)
            self.assertEqual(path.read_bytes()[:3], b"\xff\xd8\xff", p.image)

    def test_each_card_embeds_its_own_image_and_none_is_remote(self):
        uris = [explore._image_uri(p.image) for p in data.PROJECTS]
        self.assertTrue(all(u.startswith("data:image/jpeg;base64,") for u in uris))
        self.assertEqual(len(set(uris)), 3)
        for p in data.PROJECTS:
            html = explore._card_html(p)
            self.assertNotIn('src="http', html)

    def test_missing_image_does_not_break_the_card(self):
        p = data.Project("x", "Name", "Desc", "https://example.com/", "does_not_exist.jpg", "alt")
        html = explore._card_html(p)
        self.assertNotIn("<img", html)
        self.assertIn("Name", html)


class RegistryAndNavigationTests(unittest.TestCase):
    def test_explore_registered_once_in_discover(self):
        mods = [m for m in reg.implemented() if m.key == "explore"]
        self.assertEqual(len(mods), 1)
        self.assertEqual((mods[0].title, mods[0].icon, mods[0].group), ("Explore", "🔍", "Discover"))
        self.assertEqual(sum(1 for m in reg.MODULES if m.key == "explore"), 1)

    def test_discover_group_sits_between_learn_and_system_with_one_entry(self):
        groups = [g for g, _ in nav_state.nav_groups()]
        self.assertEqual(groups.count("Discover"), 1)
        self.assertEqual(groups.index("Discover"), groups.index("Learn") + 1)
        self.assertEqual(groups.index("System"), groups.index("Discover") + 1)
        items = dict(nav_state.nav_groups())["Discover"]
        self.assertEqual([m.key for m in items], ["explore"])

    def test_existing_group_order_is_unchanged_apart_from_discover(self):
        groups = [g for g, _ in nav_state.nav_groups()]
        self.assertEqual([g for g in groups if g not in ("Discover", "Companion")][:4], ["Platform", "Analysis", "QR Tools", "Learn"])
        learn = [m.key for m in dict(nav_state.nav_groups())["Learn"]]
        self.assertEqual(learn, ["learning_center", "courses", "roadmap", "internships", "websites"])

    def test_navigate_to_explore(self):
        state = {}
        self.assertEqual(nav_state.navigate(state, "explore"), "explore")

    def test_router_matches_registry(self):
        src = (ROOT / "streamlit_app.py").read_text(encoding="utf-8")
        self.assertIn('"explore": explore.render,', src)
        self.assertEqual(src.count('"explore":'), 1)


class RenderTests(unittest.TestCase):
    def render_page(self):
        fake = FakeStreamlit()
        fake.run_app()
        fake.session["view"] = "app"
        fake.session["page"] = "explore"
        fake.run_app()
        return fake

    def test_page_renders_three_cards_with_correct_links(self):
        fake = self.render_page()
        self.assertFalse(fake.st.error.called)
        md = fake.all_markdown()
        for name, url, _ in EXPECTED:
            self.assertIn(name, md)
            self.assertEqual(md.count(f'href="{url}"'), 1, url)
        self.assertEqual(md.count('class="cs-explore-btn"'), 3)
        self.assertEqual(md.count('target="_blank" rel="noopener noreferrer"'), 3)
        self.assertEqual(md.count("Explore Project →"), 3)
        self.assertEqual(md.count('class="cs-card cs-explore-card"'), 3)
        self.assertEqual(md.count("data:image/jpeg;base64,"), 3)
        for p in data.PROJECTS:
            self.assertIn(p.description, md)               # nothing truncated

    def test_rendering_does_not_change_session_state(self):
        fake = self.render_page()
        before = dict(fake.session)
        fake.run_app()
        self.assertEqual(dict(fake.session), before)

    def test_drawer_has_exactly_one_explore_button(self):
        fake = FakeStreamlit()
        fake.run_app()
        fake.session["view"] = "app"
        fake.session["page"] = "dashboard"
        fake.session["cybershield_sidebar_open"] = True
        fake.run_app()
        keys = [k for k in fake.button_keys if k and k.startswith("cs_navitem_") and k.endswith("explore")]
        self.assertEqual(len(keys), 1)
        self.assertIn("🔍", fake.button_labels[keys[0]])

    def test_dashboard_offers_open_explore(self):
        fake = FakeStreamlit()
        fake.run_app()
        fake.session["view"] = "app"
        fake.session["page"] = "dashboard"
        fake.run_app()
        self.assertIn("dash_open_explore", fake.button_keys)

    def test_html_is_escaped(self):
        p = data.Project("x", "<b>Bad</b>", "<script>alert(1)</script>", 'https://e.com/?a="b"', "none.jpg", "<i>")
        html = explore._card_html(p)
        self.assertNotIn("<script>", html)
        self.assertNotIn("<b>Bad", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn('?a="b"', html)

    def test_responsive_css_and_theme(self):
        css = explore._CSS
        self.assertIn("repeat(3, minmax(0, 1fr))", css)
        self.assertRegex(css, r"max-width: 960px[^}]*\{[^}]*repeat\(2, minmax\(0, 1fr\)\)")
        self.assertRegex(css, r"max-width: 640px[^}]*\{[^}]*minmax\(0, 1fr\)")
        self.assertIn("aspect-ratio:16 / 9", css)
        self.assertIn("object-fit:cover", css)
        for coral in ("#a0183f", "#e07856", "coral"):
            self.assertNotIn(coral, css.lower())


class DocumentationTests(unittest.TestCase):
    def test_knowledge_and_readme_describe_explore(self):
        km = (ROOT / "knowledge.md").read_text(encoding="utf-8")
        self.assertRegex(km, r"## Explore: other projects\n[^\n]*\nPage: explore")
        self.assertIn("all fifteen pages", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("## Explore", (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8"))

    def test_assets_are_not_ignored_by_git(self):
        gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertNotRegex(gi, r"(?m)^\s*(assets|\*\.jpg)")


if __name__ == "__main__":
    unittest.main()
