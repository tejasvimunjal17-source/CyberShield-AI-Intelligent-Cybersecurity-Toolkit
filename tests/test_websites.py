"""Websites (Phase 5): dataset rules, search/filters, page rendering, navigation, CyberGuide docs.

Run against tests/fake_streamlit.py, a recording stand-in. These checks show what the app asks Streamlit to
render and how the Python control flow behaves. They do NOT show how the page looks in a real browser, and they
do NOT open any link or confirm that any site, price or offer is still current.
"""

import dataclasses
import importlib
import re
import sys
import unittest
from unittest import mock

import numpy  # noqa: F401  (import before the harness patches sys.modules, so this module also runs alone)

import app_registry as reg
from components import nav_state
from content import websites as data
from content.websites import (ALL, AWARENESS_NOTE, CATEGORIES, CATEGORY_TITLES, HOSTS, K_ADVISORY, K_NEWS,
                              K_REPORTING, KINDS, NCRP_WARNING, PUBLIC_SCAN_NOTE, SAFETY_WARNING, SITES, STATUSES, Site,
                              filter_sites, site_by_id, sites_by_category)
from cyberguide.knowledge_base import load_sections, retrieve
from tests.fake_streamlit import FakeStreamlit

# Every URL the dataset may contain (official buttons and source links). Each came from the approved Phase 5
# research dataset (PHASE5_PROGRESS.md). A new link must be opened and added here by a person: this explicit set
# is the guard against invented links. Passing this test does NOT mean any link was opened or still works.
VERIFIED_URLS = frozenset({
    "https://www.netacad.com/",
    "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/support-technician/faq.html",
    "https://skillsbuild.org/",
    "https://skillsbuild.org/college-students/course-catalog/cybersecurity-fundamentals",
    "https://learn.microsoft.com/",
    "https://learn.microsoft.com/en-us/training/paths/describe-concepts-of-security-compliance-identity/",
    "https://training.fortinet.com/",
    "https://www.fortinet.com/training/cybersecurity-professionals.html",
    "https://cloud.google.com/learn",
    "https://blog.google/outreach-initiatives/education/google-skills/",
    "https://owasp.org/",
    "https://owasp.org/news/owasp-top-10-neocloud",
    "https://www.cisa.gov/news-events/cybersecurity-advisories",
    "https://krebsonsecurity.com/",
    "https://krebsonsecurity.com/about/",
    "https://www.darkreading.com/",
    "https://www.darkreading.com/about-us/d/d-id/1113937",
    "https://www.bleepingcomputer.com/",
    "https://www.bleepingcomputer.com/news/security/ransomware-gangs-team-up-to-form-extortion-cartel/",
    "https://thehackernews.com/",
    "https://thehackernews.com/p/about-us.html",
    "https://attack.mitre.org/",
    "https://www.cve.org/About/Overview",
    "https://cisa.gov/known-exploited-vulnerabilities",
    "https://nvd.nist.gov/",
    "https://nvd.nist.gov/general/cve-process",
    "https://www.cisa.gov/known-exploited-vulnerabilities-catalog",
    "https://www.shodan.io/",
    "https://www.virustotal.com/",
    "https://tryhackme.com/",
    "https://tryhackme.com/compare/hackthebox",
    "https://www.hackthebox.com/",
    "https://help.hackthebox.com/en/articles/7257535-htb-labs-subscriptions",
    "https://overthewire.org/wargames/",
    "https://www.github.com/OverTheWireOrg/OverTheWire-website",
    "https://cylabacademy.org/",
    "https://cylabacademy.org/about.html",
    "https://portswigger.net/web-security",
    "https://cyberdefenders.org/",
    "https://cyberdefenders.org/labs",
    "https://blueteamlabs.online",
    "https://securityblueteam.helpscoutdocs.com/article/18-blue-team-labs-online",
    "https://www.cert-in.org.in/",
    "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jan/doc2026123764501.pdf",
    "https://cybercrime.gov.in",
    "https://pib.gov.in/PressReleasePage.aspx?PRID=2241336",
    "https://i4c.mha.gov.in/cyber-crime-categories.aspx",
    "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/oct/doc2025108660701.pdf",
    "https://www.csk.gov.in/",
    "https://dbtindia.gov.in/sites/default/files/Copy%20of%20Ministry%20of%20Science%20and%20Technology%20Department%20of%20Biotechnology%20%282%29-2.pdf",
    "https://www.infosecawareness.in/",
    "https://negd.gov.in/wp-content/uploads/2025/12/Press-Release_Press-Information-Bureau2-4.pdf",
    "https://sancharsaathi.gov.in/",
    "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/dec/doc2025122715201.pdf",
    "https://rbi.org.in/web/rbi/financial-education",
    "https://website.rbi.org.in/web/rbi/rbi-kehta-hai/raju-and-forty-thieves",
    "https://www.npci.org.in/",
})

EXPECTED_SAFETY = ("Use cybersecurity tools and practical labs only in authorised environments. Never test systems "
                   "without permission or upload confidential information to public scanning services.")
EXCLUDED_WORDS = ("sans cyber aces", "cyber aces", "picoctf.org", "securityweek", "microsoft security blog",
                  "google cloud security blog", "exploit-db", "exploit database", "urlhaus", "abuseipdb",
                  "haveibeenpwned", "have i been pwned", "cve.mitre.org")
IDS = ("cisco-networking-academy ibm-skillsbuild microsoft-learn fortinet-training-institute google-skills owasp "
       "cisa-advisories krebs-on-security dark-reading bleepingcomputer the-hacker-news "
       "mitre-attack cve-program nvd cisa-kev shodan virustotal "
       "tryhackme hack-the-box overthewire cylab-security-academy portswigger-web-security-academy cyberdefenders blue-team-labs-online "
       "cert-in ncrp i4c cyber-swachhta-kendra infosecawareness sanchar-saathi rbi-kehta-hai npci").split()


def _read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def _s(site_id) -> Site:
    return site_by_id(site_id)


def _text(s: Site) -> str:
    return " ".join([s.name, s.owner, s.description, s.purpose, s.audience, s.access, s.account, s.hands_on,
                     s.credentials, s.caution, s.evidence, *s.limits]).lower()


class DatasetTests(unittest.TestCase):
    def test_exactly_the_32_approved_entries_with_unique_stable_ids(self):
        ids = [s.id for s in SITES]
        self.assertEqual(len(ids), 32)
        self.assertEqual(len(set(ids)), 32)
        self.assertEqual(ids, IDS)
        self.assertEqual(data.SITE_IDS, tuple(IDS))
        for i in ids:
            self.assertRegex(i, r"^[a-z0-9-]+$")

    def test_required_fields_and_vocabularies(self):
        for s in SITES:
            for field in ("id", "name", "owner", "category", "kind", "description", "purpose", "audience", "access",
                          "account", "hands_on", "credentials", "official_url", "button_label", "source_url",
                          "evidence", "last_verified", "status"):
                self.assertTrue(str(getattr(s, field)).strip(), f"{s.id}.{field}")
            self.assertIn(s.category, data.CATEGORY_KEYS, s.id)
            self.assertIn(s.kind, KINDS, s.id)
            self.assertIn(s.status, STATUSES, s.id)
            self.assertRegex(s.last_verified, r"^\d{4}-\d{2}-\d{2}$")
            self.assertEqual(s.last_verified, "2026-11-28")

    def test_five_approved_categories_and_assignments(self):
        self.assertEqual(CATEGORY_TITLES, ("Learning", "News and Official Advisories", "Research and Vulnerability Resources",
                                           "Practical Labs and Challenges", "Indian Cybersecurity and Digital Safety"))
        self.assertEqual({k: sum(1 for s in SITES if s.category == k) for k in data.CATEGORY_KEYS},
                         {"learning": 6, "news": 5, "research": 6, "labs": 7, "india": 8})
        by = {k: [s.id for s in SITES if s.category == k] for k in data.CATEGORY_KEYS}
        self.assertEqual(by["learning"], IDS[0:6])
        self.assertEqual(by["news"], IDS[6:11])
        self.assertEqual(by["research"], IDS[11:17])
        self.assertEqual(by["labs"], IDS[17:24])
        self.assertEqual(by["india"], IDS[24:32])

    def test_urls_are_https_allow_listed_and_in_the_explicit_verified_list(self):
        for s in SITES:
            for url in (s.official_url, s.source_url):
                self.assertTrue(url.startswith("https://"), f"{s.id}: {url}")
                self.assertIn(url.split("/")[2], HOSTS, f"{s.id}: {url}")
                self.assertIn(url, VERIFIED_URLS, f"{s.id}: unverified link {url}")
                self.assertNotIn(" ", url)
        used = {u for s in SITES for u in (s.official_url, s.source_url)}
        self.assertEqual(used, set(VERIFIED_URLS), "the verified list must match the dataset exactly")

    def test_no_placeholder_or_composed_urls(self):
        blob = " ".join(s.official_url + " " + s.source_url for s in SITES).lower()
        for bad in ("example.com", "todo", "xxx", "localhost", "127.0.0.1", "bit.ly", "lorem", "placeholder"):
            self.assertNotIn(bad, blob, bad)
        self.assertNotIn("aa20-258a", blob)           # advisory PDFs were composed from titles and removed
        self.assertNotIn("aa23-074a", blob)

    def test_status_totals_and_i4c_correction(self):
        counts = {st: sum(1 for s in SITES if s.status == st) for st in STATUSES}
        self.assertEqual(counts, {"Verified": 13, "Partially Verified": 14, "Access Limited": 5,
                                  "Paid Service": 0, "Unverified": 0})
        self.assertEqual({s.id for s in SITES if s.status == "Access Limited"},
                         {"google-skills", "tryhackme", "hack-the-box", "cyberdefenders", "blue-team-labs-online"})
        i4c = _s("i4c")
        self.assertEqual(i4c.status, "Partially Verified")
        self.assertEqual(i4c.official_url, "https://i4c.mha.gov.in/cyber-crime-categories.aspx")
        self.assertEqual(i4c.button_label, "Open I4C Cybercrime Categories Page")
        self.assertIn("this page was not opened", " ".join(i4c.limits))
        self.assertIn("National Cyber Crime Reporting Portal", i4c.purpose)
        self.assertIn("National Cyber Crime Reporting Portal", i4c.caution)
        for claim in ("current content is verified", "verified page", "up to date"):
            self.assertNotIn(claim, _text(i4c))

    def test_excluded_websites_are_absent(self):
        links = " ".join(s.official_url.lower() + " " + s.source_url.lower() for s in SITES)
        text = " ".join(_text(s) + " " + " ".join(s.keywords).lower() for s in SITES)
        for word in EXCLUDED_WORDS:
            self.assertNotIn(word, links, word)                   # never linked
            if word != "cve.mitre.org":                            # the CVE card may say the old address is NOT used
                self.assertNotIn(word, text, word)

    def test_cve_uses_the_canonical_cve_org_address(self):
        self.assertEqual(_s("cve-program").official_url, "https://www.cve.org/About/Overview")
        self.assertIn("cve.mitre.org address is not used", " ".join(_s("cve-program").limits))

    def test_news_is_never_presented_as_an_official_advisory(self):
        news = [s for s in SITES if s.kind == K_NEWS]
        self.assertEqual([s.id for s in news], ["krebs-on-security", "dark-reading", "bleepingcomputer", "the-hacker-news"])
        for s in news:
            self.assertIn("not an official advisory", " ".join(s.limits) + s.purpose)
            self.assertEqual(s.category, "news")
        self.assertEqual([s.id for s in SITES if s.kind == K_ADVISORY], ["cisa-advisories", "cert-in"])
        for s in SITES:
            if s.kind == K_ADVISORY:
                self.assertNotIn("independent", s.owner.lower())

    def test_government_portals_are_distinguished_from_private_services(self):
        self.assertEqual([s.id for s in SITES if s.kind == K_REPORTING], ["ncrp"])
        ncrp = _s("ncrp")
        self.assertEqual(ncrp.kind, "Official government reporting portal")
        self.assertIn("official government portal", ncrp.description)
        self.assertIn("complaint portal, not an education site", ncrp.purpose)
        self.assertEqual(ncrp.button_label, "Open Official Reporting Portal")
        self.assertEqual(ncrp.official_url, "https://cybercrime.gov.in")
        for private in ("shodan", "tryhackme", "hack-the-box", "cyberdefenders", "blue-team-labs-online"):
            self.assertTrue(_s(private).commercial, private)
        self.assertEqual({s.id for s in SITES if s.commercial},
                         {"shodan", "tryhackme", "hack-the-box", "cyberdefenders", "blue-team-labs-online"})
        for gov in ("cisa-advisories", "cert-in", "ncrp", "i4c", "cyber-swachhta-kendra", "infosecawareness", "sanchar-saathi"):
            self.assertFalse(_s(gov).commercial, gov)

    def test_ncrp_fake_portal_and_unblock_warnings(self):
        c = _s("ncrp").caution
        for needle in ("Type the official address cybercrime.gov.in", "yourself", "Fake copies of the portal exist",
                       "Never pay anyone to \"unblock\" a device"):
            self.assertIn(needle, c)
        self.assertEqual(c, NCRP_WARNING)
        self.assertIn("1930", _s("ncrp").description)

    def test_awareness_resources_are_not_complaint_portals(self):
        for sid in ("infosecawareness", "rbi-kehta-hai", "npci"):
            s = _s(sid)
            self.assertEqual(s.kind, "Official awareness resource")
            self.assertIn(AWARENESS_NOTE, s.limits)
        self.assertIn("not a complaint portal", _s("npci").description)
        self.assertIn("not a complaint portal", _s("cyber-swachhta-kendra").description)

    def test_public_scanning_and_shodan_cautions(self):
        vt = _s("virustotal")
        self.assertIn(PUBLIC_SCAN_NOTE, vt.caution)
        self.assertIn("Never upload confidential files", vt.caution)
        self.assertIn("Looking up a hash or URL is different from uploading a file", vt.caution)
        self.assertEqual(vt.kind, "Public scanning or search service")
        self.assertIn("project's documentation", vt.access)
        sh = _s("shodan")
        self.assertIn("own or are authorised to assess", sh.caution)
        self.assertEqual(sh.kind, "Public scanning or search service")
        self.assertIn("not verified", sh.access)
        self.assertNotEqual(sh.status, "Verified")

    def test_labs_are_authorised_environments_and_free_access_is_not_overclaimed(self):
        for sid in IDS[17:24]:
            s = _s(sid)
            self.assertEqual(s.kind, "Practice lab or challenge platform")
            self.assertTrue(s.hands_on.lower().startswith("yes"), sid)
        for sid in ("tryhackme", "hack-the-box", "cyberdefenders", "blue-team-labs-online"):
            self.assertEqual(_s(sid).status, "Access Limited")
            self.assertRegex(_s(sid).access.lower(), r"free|paid")
            self.assertIn("paid", _s(sid).access.lower())
        self.assertIn("separate paid subscriptions", _s("hack-the-box").access)
        self.assertEqual(_s("portswigger-web-security-academy").status, "Verified")

    def test_cylab_relationship_to_picoctf_stays_qualified(self):
        c = _s("cylab-security-academy")
        self.assertIn("Third-party sources identify it as the continuation of the picoCTF platform", c.description)
        self.assertIn("this site does not use that name", c.description)
        self.assertIn("stated only by third-party sources", " ".join(c.limits))
        self.assertNotIn("picoctf.org", c.official_url + c.source_url)

    def test_no_prices_and_no_invented_pricing_claims(self):
        blob = " ".join(_text(s) for s in SITES)
        self.assertIsNone(re.search(r"[$\u20b9\u00a3\u20ac]\s?\d", blob))
        for bad in ("per month", "/month", "per year", "/year", "usd", "inr", "rupees"):
            self.assertNotIn(bad, blob, bad)
        for sid in ("tryhackme", "hack-the-box", "cyberdefenders", "blue-team-labs-online", "portswigger-web-security-academy"):
            self.assertIn("no prices", " ".join([_s(sid).access]).lower(), sid)

    def test_editorial_judgements_are_labelled_not_presented_as_facts(self):
        for sid in ("mitre-attack", "cve-program", "nvd", "shodan"):
            self.assertIn("editorial judgement", _s(sid).audience, sid)
        self.assertIn("editorial judgement", _s("virustotal").audience)
        self.assertIn("editorial judgement", _s("cisa-kev").audience)
        for s in SITES:
            if "beginner" in s.audience.lower() and "editorial" not in s.audience.lower():
                self.assertRegex(s.audience.lower(), r"own claim|own pages|own wording|third-party|labelled|guides|paths|exist|beginners",
                                 f"{s.id}: beginner claim needs a stated basis")

    def test_unknowns_are_displayed_honestly(self):
        blob = " ".join(_text(s) for s in SITES)
        self.assertGreaterEqual(blob.count("not stated"), 8)
        self.assertGreaterEqual(blob.count("not verified"), 8)
        self.assertEqual(_s("google-skills").account, "Not verified")
        self.assertEqual(_s("owasp").hands_on, "Not verified (no lab claims are made)")
        self.assertIn("no free security course was verified", _s("google-skills").purpose)

    def test_learning_hubs_do_not_duplicate_the_courses_page(self):
        for sid in ("cisco-networking-academy", "ibm-skillsbuild", "microsoft-learn", "fortinet-training-institute"):
            t = _text(_s(sid))
            self.assertIn("courses page", t)
            for dup in ("hours", "weeks", "introduction to cybersecurity", "ethical hacker", "networking essentials"):
                self.assertNotIn(dup, t, f"{sid}: {dup}")

    def test_certificates_are_not_overclaimed(self):
        self.assertIn("separate and paid", _s("cisco-networking-academy").credentials)
        self.assertIn("not a professional certification", _s("ibm-skillsbuild").credentials)
        self.assertEqual(_s("microsoft-learn").credentials, "No completion certificate verified")
        for s in SITES:
            self.assertNotIn("free certificate", _text(s))

    def test_safety_text_constants(self):
        self.assertEqual(SAFETY_WARNING, EXPECTED_SAFETY)
        self.assertEqual(data.SAFETY_WARNING, EXPECTED_SAFETY)
        for step in ("cybersecurity fundamentals", "networking and operating system", "security awareness", "authorised beginner labs",
                     "official security advisories", "vulnerability databases", "portfolio", "responsible disclosure"):
            self.assertTrue(any(step in r.lower() for r in data.RECOMMENDATION_STEPS), step)
        self.assertEqual(len(data.RECOMMENDATION_STEPS), 8)
        self.assertIn("not a guarantee of any job or certification", data.RECOMMENDATION_NOTE)

    def test_no_attack_instructions_in_the_data(self):
        blob = " ".join(_text(s) for s in SITES)
        for bad in ("exploit this", "step-by-step attack", "how to hack", "bypass", "crack passwords", "ddos"):
            self.assertNotIn(bad, blob, bad)


class FilterTests(unittest.TestCase):
    def ids(self, **kw):
        return [s.id for s in filter_sites(SITES, **kw)]

    def test_defaults_and_name_search(self):
        self.assertEqual(self.ids(), IDS)
        self.assertEqual(self.ids(query="   "), IDS)
        self.assertEqual(len(filter_sites(SITES, query=None)), 32)
        self.assertEqual(self.ids(query="shodan"), ["shodan"])
        self.assertEqual(self.ids(query="TRYHACKME"), ["tryhackme"])
        self.assertEqual(self.ids(query="hack the box"), ["hack-the-box"])
        self.assertEqual(self.ids(query="cert-in"), ["cert-in", "cyber-swachhta-kendra"])

    def test_keyword_search(self):
        self.assertEqual(self.ids(query="upi"), ["npci"])
        self.assertEqual(self.ids(query="advisory"), ["cisa-advisories", "cert-in"])
        self.assertEqual(self.ids(query="1930"), ["ncrp"])
        self.assertEqual(self.ids(query="wargames"), ["overthewire"])
        self.assertEqual(self.ids(query="cvss"), ["nvd"])
        self.assertEqual(self.ids(query="labs"), ["google-skills", "tryhackme", "hack-the-box", "portswigger-web-security-academy",
                                                  "blue-team-labs-online"])        # the last matches by name

    def test_search_uses_names_owners_types_and_keywords_only(self):
        self.assertEqual(self.ids(query="coursera"), [])
        self.assertEqual(self.ids(query="zzzz-nothing"), [])
        self.assertEqual(self.ids(query="carnegie"), ["cylab-security-academy"])      # owner

    def test_category_filter(self):
        for title, expected in zip(CATEGORY_TITLES, (IDS[0:6], IDS[6:11], IDS[11:17], IDS[17:24], IDS[24:32])):
            self.assertEqual(self.ids(category=title), expected, title)
        self.assertEqual(self.ids(category="Not a category"), [])

    def test_kind_filter(self):
        self.assertEqual(self.ids(kind="Official government reporting portal"), ["ncrp"])
        self.assertEqual(self.ids(kind="Independent news"), ["krebs-on-security", "dark-reading", "bleepingcomputer", "the-hacker-news"])
        self.assertEqual(self.ids(kind="Official advisory"), ["cisa-advisories", "cert-in"])
        self.assertEqual(self.ids(kind="Public scanning or search service"), ["shodan", "virustotal"])
        self.assertEqual(sum(len(self.ids(kind=k)) for k in KINDS), 32)

    def test_verification_status_filter(self):
        self.assertEqual(len(self.ids(status="Verified")), 13)
        self.assertEqual(len(self.ids(status="Partially Verified")), 14)
        self.assertEqual(len(self.ids(status="Access Limited")), 5)
        self.assertEqual(self.ids(status="Paid Service"), [])
        self.assertEqual(self.ids(status="Unverified"), [])
        self.assertIn("i4c", self.ids(status="Partially Verified"))
        self.assertNotIn("i4c", self.ids(status="Verified"))
        self.assertEqual(sum(len(self.ids(status=s)) for s in STATUSES), 32)

    def test_filters_combine_with_and(self):
        self.assertEqual(self.ids(category="Indian Cybersecurity and Digital Safety", status="Verified"),
                         ["cert-in", "ncrp", "cyber-swachhta-kendra", "infosecawareness"])
        self.assertEqual(self.ids(category="Practical Labs and Challenges", status="Access Limited"),
                         ["tryhackme", "hack-the-box", "cyberdefenders", "blue-team-labs-online"])
        self.assertEqual(self.ids(query="labs", status="Verified"), ["portswigger-web-security-academy"])
        self.assertEqual(self.ids(category="Learning", kind="Official advisory"), [])

    def test_sections_keep_order_and_omit_empty_ones(self):
        groups = sites_by_category(SITES)
        self.assertEqual([g[0] for g in groups], ["learning", "news", "research", "labs", "india"])
        self.assertEqual([len(g[3]) for g in groups], [6, 5, 6, 7, 8])
        only = sites_by_category(filter_sites(SITES, kind="Independent news"))
        self.assertEqual([g[0] for g in only], ["news"])
        self.assertEqual(sites_by_category([]), [])


class PageBase(unittest.TestCase):
    def setUp(self):
        self.fake = FakeStreamlit()
        self.st = self.fake.st
        self.values = {}
        self.st.text_input.side_effect = lambda *a, **k: self.values.get("query", "")
        self.st.selectbox.side_effect = lambda label, options, **k: self.values.get(label, ALL)
        self.mods = mock.patch.dict(sys.modules, {"streamlit": self.st})
        self.mods.start()
        self._purge()
        self.page = importlib.import_module("views.websites")

    def tearDown(self):
        self._purge()
        self.mods.stop()

    @staticmethod
    def _purge():
        for name in [m for m in list(sys.modules) if m.split(".")[0] in ("views", "components")]:
            del sys.modules[name]

    def html(self):
        return "\n".join(c.args[0] for c in self.st.markdown.call_args_list if c.kwargs.get("unsafe_allow_html"))

    def md(self):
        return "\n".join(c.args[0] for c in self.st.markdown.call_args_list if not c.kwargs.get("unsafe_allow_html"))


class PageRenderTests(PageBase):
    def test_renders_header_warning_sections_and_all_cards(self):
        self.page.render()
        self.st.title.assert_called_once_with("Websites")
        warnings = [c.args[0] for c in self.st.warning.call_args_list]
        self.assertEqual(warnings, [EXPECTED_SAFETY, EXPECTED_SAFETY])         # prominently at the top, and with the learning sequence
        self.assertIn("were not opened in a browser and links were not live-tested", self.st.info.call_args_list[0].args[0])
        self.assertEqual([c.args[0] for c in self.st.subheader.call_args_list],
                         [*CATEGORY_TITLES, "Safe Usage and Learning Recommendations"])
        html = self.html()
        self.assertEqual(html.count('class="cs-card"'), 32)
        for s in SITES:
            self.assertIn(s.name.replace("&", "&amp;"), html)
        self.assertIn("Showing 32 of 32 websites.", str(self.st.caption.call_args_list))

    def test_cards_show_the_required_fields_and_status_badges(self):
        self.page.render()
        html = self.html()
        for label in ("Run by:", "Main purpose:", "Audience and beginner suitability:", "Access:", "Account:", "Hands-on labs:",
                      "Certificates or badges:", "Last verified 2026-11-28", "Evidence:"):
            self.assertEqual(html.count(label), 32, label)
        self.assertEqual(html.count(">Verified<"), 13)
        self.assertEqual(html.count(">Partially Verified<"), 14)
        self.assertEqual(html.count(">Access Limited<"), 5)
        self.assertEqual(html.count(">Commercial service<"), 5)
        self.assertEqual(html.count('target="_blank" rel="noopener noreferrer"'), 32)
        for s in SITES:
            self.assertIn(s.source_url.replace("&", "&amp;"), html)

    def test_kind_labels_keep_news_advisories_and_portals_apart(self):
        self.page.render()
        html = self.html()
        self.assertEqual(html.count(">Independent news<"), 4)
        self.assertEqual(html.count(">Official advisory<"), 2)
        self.assertEqual(html.count(">Official government reporting portal<"), 1)
        self.assertEqual(html.count(">Official awareness resource<"), 3)
        self.assertEqual(html.count(">Public scanning or search service<"), 2)

    def test_external_buttons_have_unique_labels_and_the_approved_urls(self):
        self.page.render()
        calls = self.st.link_button.call_args_list
        self.assertEqual([c.args[1] for c in calls], [s.official_url for s in SITES])
        labels = [c.args[0] for c in calls]
        self.assertEqual(len(labels), 32)
        self.assertEqual(len(set(labels)), 32)                       # duplicate link buttons would raise in Streamlit
        for label, s in zip(labels, SITES):
            self.assertEqual(label, f"{s.button_label} → {s.name}")
        self.assertTrue(all(c.args[1].startswith("https://") for c in calls))
        self.assertIn("Open I4C Cybercrime Categories Page → Indian Cyber Crime Coordination Centre (I4C)", labels)
        self.assertIn("Open Official Reporting Portal → National Cyber Crime Reporting Portal (NCRP)", labels)
        self.assertFalse([l for l in labels if "Apply" in l or "Visit Official Course" in l])

    def test_ncrp_card_is_labelled_and_carries_the_fake_portal_warning(self):
        self.page.render()
        cards = re.split(r'(?=<div class="cs-card">)', self.html())
        ncrp = next(c for c in cards if "National Cyber Crime Reporting Portal (NCRP)</h4>" in c)
        for needle in ("Official government reporting portal", "Fake copies of the portal exist", "Type the official address cybercrime.gov.in",
                       "Never pay anyone to &quot;unblock&quot; a device", "complaint portal, not an education site"):
            self.assertIn(needle, ncrp)
        self.assertIn(AWARENESS_NOTE, [c.args[0] for c in self.st.info.call_args_list])

    def test_i4c_card_does_not_claim_the_page_was_verified(self):
        self.page.render()
        cards = re.split(r'(?=<div class="cs-card">)', self.html())
        i4c = next(c for c in cards if "(I4C)</h4>" in c)
        self.assertIn(">Partially Verified<", i4c)
        self.assertNotIn(">Verified<", i4c)
        self.assertIn("use the National Cyber Crime Reporting Portal, not this page", i4c)
        self.assertIn("this page was not opened, and its current content and availability are not confirmed", self.md())

    def test_scanning_service_cautions_are_visible_on_their_cards(self):
        self.page.render()
        cards = re.split(r'(?=<div class="cs-card">)', self.html())
        vt = next(c for c in cards if "<h4>VirusTotal</h4>" in c)
        self.assertIn("may expose the files or information you give them", vt)
        self.assertIn("Never upload confidential files", vt)
        sh = next(c for c in cards if "<h4>Shodan</h4>" in c)
        self.assertIn("Only look at devices and networks you own or are authorised to assess", sh)
        self.assertIn(">Commercial service<", sh)

    def test_learning_sequence_and_second_safety_warning(self):
        self.page.render()
        md = self.md()
        for n, step in enumerate(data.RECOMMENDATION_STEPS, 1):
            self.assertIn(f"{n}. {step}", md)
        self.assertIn("A suggested learning sequence", md)
        self.assertIn(data.RECOMMENDATION_NOTE, str(self.st.caption.call_args_list))

    def test_limits_are_in_expanders_and_two_column_layout(self):
        self.page.render()
        self.assertEqual(self.st.expander.call_count, 1 + sum(1 for s in SITES if s.limits))
        md = self.md()
        for s in SITES:
            for x in s.limits:
                self.assertIn(x.replace("$", "\\$"), md)
        widths = [c.args[0] for c in self.st.columns.call_args_list]
        self.assertTrue(all(isinstance(w, int) for w in widths))
        self.assertEqual(len(widths), 2 + sum((len(g[3]) + 1) // 2 for g in sites_by_category(SITES)))
        self.assertEqual(widths[0], 3)          # quick links
        self.assertEqual(widths[1], 3)          # filters
        self.assertTrue(all(w == 2 for w in widths[2:]))

    def test_filter_widgets_use_only_websites_keys_and_a_reset_button(self):
        self.page.render()
        calls = list(self.st.text_input.call_args_list) + list(self.st.selectbox.call_args_list)
        self.assertEqual(len(calls), 4)
        self.assertTrue(all(c.kwargs["key"].startswith("websites_") for c in calls))
        options = {c.args[0]: c.args[1] for c in self.st.selectbox.call_args_list}
        self.assertEqual(options["Category"], [ALL, *CATEGORY_TITLES])
        self.assertEqual(options["Type of website"], [ALL, *KINDS])
        self.assertEqual(options["Verification status"], [ALL, *STATUSES])
        last = self.st.button.call_args_list[-1].kwargs
        self.assertEqual(last["key"], "websites_reset")
        self.assertIs(last["on_click"], self.page._reset)

    def test_quick_links_use_go_to_as_the_callback_and_keys_are_unique(self):
        self.page.render()
        calls = self.st.button.call_args_list
        keys = [c.kwargs["key"] for c in calls]
        self.assertEqual(len(keys), len(set(keys)))
        by_key = {c.kwargs["key"]: c.kwargs for c in calls}
        for key in ("courses", "roadmap", "internships"):
            kw = by_key[f"websites_top_{key}"]
            self.assertIs(kw["on_click"], self.page.go_to)
            self.assertEqual(kw["args"], (key,))
        self.assertFalse(self.st.rerun.called)

    def test_search_category_kind_and_status_change_the_cards(self):
        self.values["query"] = "shodan"
        self.page.render()
        self.assertEqual(self.st.link_button.call_count, 1)
        self.assertIn("Showing 1 of 32 websites.", str(self.st.caption.call_args_list))
        self.st.reset_mock()
        self.values.update({"query": "", "Category": "Practical Labs and Challenges"})
        self.page.render()
        self.assertEqual(self.st.link_button.call_count, 7)
        self.st.reset_mock()
        self.values.update({"Category": ALL, "Type of website": "Official government reporting portal"})
        self.page.render()
        self.assertEqual([c.args[1] for c in self.st.link_button.call_args_list], ["https://cybercrime.gov.in"])
        self.st.reset_mock()
        self.values.update({"Type of website": ALL, "Verification status": "Access Limited"})
        self.page.render()
        self.assertEqual(self.st.link_button.call_count, 5)

    def test_empty_results_show_a_message_and_still_show_the_safety_section(self):
        self.values["query"] = "zzzz-nothing"
        self.page.render()
        self.assertFalse(self.st.link_button.called)
        self.assertEqual(self.html().count('class="cs-card"'), 0)
        self.assertIn("No websites match", self.st.info.call_args_list[-1].args[0])
        self.assertIn("Showing 0 of 32 websites.", str(self.st.caption.call_args_list))
        self.assertEqual([c.args[0] for c in self.st.subheader.call_args_list], ["Safe Usage and Learning Recommendations"])
        self.assertEqual([c.args[0] for c in self.st.warning.call_args_list], [EXPECTED_SAFETY, EXPECTED_SAFETY])

    def test_unexpected_widget_values_fall_back_to_no_filter(self):
        self.values.update({"Category": "Hacked", "Type of website": 7, "query": 3})
        self.page.render()
        self.assertEqual(self.st.link_button.call_count, 32)

    def test_reset_clears_only_the_websites_keys(self):
        self.fake.session.update({"websites_query": "x", "websites_category": "Learning", "websites_kind": "Independent news",
                                  "websites_status": "Verified", "page": "websites", "guide_history": ["keep"]})
        self.page._reset()
        s = self.fake.session
        self.assertEqual((s["websites_query"], s["websites_category"], s["websites_kind"], s["websites_status"]), ("", ALL, ALL, ALL))
        self.assertEqual((s["page"], s["guide_history"]), ("websites", ["keep"]))

    def test_dollar_signs_and_html_are_escaped(self):
        hostile = dataclasses.replace(_s("owasp"), name="<script>alert(1)</script>", description="<img src=x onerror=1> & US$5",
                                      caution="<b>x</b> US$6", limits=("US$5 and US$6",),
                                      source_url='https://owasp.org/"onmouseover="x', evidence="<i>e</i>")
        with mock.patch.object(self.page, "SITES", (hostile,)):
            self.page.render()
        html = self.html()
        for raw in ("<script>", "<img", "<b>", "<i>"):
            self.assertNotIn(raw, html)
        self.assertNotIn('"onmouseover="', html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn("US&#36;5", html)
        self.assertIn("US\\$5 and US\\$6", self.md())
        self.st.reset_mock()
        self.page.render()
        for text in (self.md(), self.html()):
            self.assertIsNone(re.search(r"(?<![\\&#])\$", text.replace("&#36;", "")))

    def test_rendering_writes_no_state_and_has_no_network_or_hard_coded_data(self):
        before = dict(self.fake.session)
        self.page.render()
        self.assertEqual(dict(self.fake.session), before)
        src = _read("views/websites.py")
        for banned in ("import requests", "import urllib", "import subprocess", "import os", "from backend", "from config",
                       "Site(", "https://", "http://"):
            self.assertNotIn(banned, src)


class IntegrationTests(unittest.TestCase):
    def test_registry_entry_order_and_single_learn_group(self):
        m = reg.get_module("websites")
        self.assertEqual((m.key, m.title, m.icon, m.group, m.status), ("websites", "Websites", "🌐", "Learn", "implemented"))
        self.assertEqual(len(reg.implemented_keys()), 15)
        groups = nav_state.nav_groups()
        names = [g for g, _ in groups]
        self.assertEqual(names.count("Learn"), 1)
        self.assertEqual(names, ["Platform", "Companion", "Analysis", "QR Tools", "Protect", "Learn", "Discover", "System"])
        self.assertEqual([x.key for x in dict(groups)["Learn"]], ["learning_center", "courses", "roadmap", "internships", "websites"])
        self.assertEqual([x.title for x in dict(groups)["Learn"]],
                         ["Security Learning Center", "Courses", "Roadmap", "Internships", "Websites"])
        self.assertEqual(nav_state.NAV_GROUP_ORDER, ("Platform", "Companion", "Analysis", "QR Tools", "Protect", "Learn", "Discover", "System"))

    def test_router_wiring_and_sync_assertion_are_intact(self):
        src = _read("streamlit_app.py")
        for entry in ('"websites": websites.render,', '"internships": internships.render,', '"roadmap": roadmap.render,',
                      '"courses": courses.render,', '"cyber_hygiene": cyber_hygiene.render,', '"learning_center": learning_center.render,'):
            self.assertIn(entry, src)
        self.assertIn("assert set(PAGES) == set(reg.implemented_keys())", src)

    def test_dashboard_derives_cards_from_the_registry_without_hard_coding_websites(self):
        src = _read("views/dashboard.py")
        self.assertNotIn('"websites"', src)
        self.assertNotIn("Websites", src)

    def test_navigate_opens_websites_and_closes_the_drawer(self):
        state = {nav_state.SIDEBAR_KEY: True, "page": "dashboard", "guide_history": ["keep"]}
        self.assertEqual(nav_state.navigate(state, "websites"), "websites")
        self.assertFalse(nav_state.is_sidebar_open(state))
        self.assertEqual(state["guide_history"], ["keep"])


class ShieldFlowTests(unittest.TestCase):
    def setUp(self):
        self.fake = FakeStreamlit()
        self.fake.st.tabs.side_effect = lambda labels: [mock.MagicMock() for _ in labels]
        self.fake.run_app()
        self.fake.press("landing_cta_hero")
        self.fake.run_app()

    def toggle(self):
        self.fake.press("cybershield_navtoggle_btn")
        self.fake.run_app()

    def test_websites_opens_through_the_shield_highlights_and_closes_the_drawer(self):
        self.fake.session["guide_history"] = [{"role": "user", "content": "keep"}]
        self.toggle()
        self.assertIn("cs_navitem_websites", self.fake.button_keys)
        self.assertIn("🌐", self.fake.button_labels["cs_navitem_websites"])
        self.fake.press("cs_navitem_websites")
        self.assertEqual(self.fake.session["page"], "websites")
        self.assertFalse(self.fake.session[nav_state.SIDEBAR_KEY])
        self.fake.run_app()
        self.assertFalse(self.fake.st.error.called)
        self.fake.st.title.assert_called_with("Websites")
        self.assertEqual(self.fake.st.link_button.call_count, 32)
        self.toggle()
        active = [k for k in self.fake.button_keys if k and k.startswith("cs_navitem_active_")]
        self.assertEqual(active, ["cs_navitem_active_websites"])
        self.assertEqual(self.fake.session["guide_history"][0]["content"], "keep")
        keys = [k for k in self.fake.button_keys if k]
        self.assertEqual(len(keys), len(set(keys)), "duplicate widget keys")

    def test_quick_links_open_the_real_pages(self):
        for key, page, title in (("websites_top_courses", "courses", "Courses"), ("websites_top_roadmap", "roadmap", "Roadmap"),
                                 ("websites_top_internships", "internships", "Internships")):
            self.fake.session["page"] = "websites"
            self.fake.run_app()
            self.assertIn(key, self.fake.button_keys)
            self.fake.press(key)
            self.fake.run_app()
            self.assertEqual(self.fake.session["page"], page)
            self.assertFalse(self.fake.st.error.called, page)
            self.fake.st.title.assert_called_with(title)

    def test_every_earlier_page_still_opens_from_the_drawer(self):
        for key in ("learning_center", "courses", "roadmap", "internships", "cyber_hygiene"):
            self.toggle()
            self.assertIn(f"cs_navitem_{key}", self.fake.button_keys)
            self.fake.press(f"cs_navitem_{key}")
            self.assertEqual(self.fake.session["page"], key)
            self.fake.run_app()
            self.assertFalse(self.fake.st.error.called, key)

    def test_dashboard_lists_websites_automatically_from_the_registry(self):
        self.assertIn("Open Websites", self.fake.button_labels.values())
        self.assertIn("dash_open_websites", self.fake.button_keys)

    def test_every_page_renders_and_the_count_is_15(self):
        self.assertEqual(len(reg.implemented_keys()), 15)
        for key in reg.implemented_keys():
            fake = FakeStreamlit()
            fake.st.tabs.side_effect = lambda labels: [mock.MagicMock() for _ in labels]
            fake.run_app()
            fake.session["view"] = "app"
            fake.session["page"] = key
            fake.run_app()
            self.assertFalse(fake.st.error.called, key)


class KnowledgeTests(unittest.TestCase):
    def sections(self):
        return [s for s in load_sections() if s.page == "websites"]

    def test_topics_exist_with_page_key_and_fit_the_engine_limit(self):
        secs = self.sections()
        self.assertEqual(len(secs), 2)
        body = " ".join(s.body for s in secs)
        for needle in ("page key websites", "Learn group", "Open Websites", "32 cybersecurity websites", "Reset filters",
                       "Partially Verified", "Access Limited", "authorised environments", "never upload confidential",
                       "National Cyber Crime Reporting Portal", "cybercrime.gov.in", "fake copies", "never pay anyone to unblock",
                       "CISA advisories", "independent news sites, not official advisories", "Shodan", "VirusTotal",
                       "I4C", "Partially Verified", "not complaint portals", "Links were not live-tested", *CATEGORY_TITLES):
            self.assertIn(needle, body, needle)
        for s in secs:
            self.assertLessEqual(len(s.body), 1800, "engine truncates sections at 1800 characters")

    def test_knowledge_matches_the_implementation(self):
        body = " ".join(s.body for s in self.sections()).lower()
        for banned in ("sans cyber aces", "picoctf.org", "securityweek", "exploit database", "urlhaus", "abuseipdb",
                       "have i been pwned", "cve.mitre.org", "free certificate"):
            self.assertNotIn(banned, body, banned)
        for s in SITES:
            if s.category == "labs":
                self.assertIn(s.name.split(" (")[0].lower().replace("web security academy", "portswigger web security academy"), body)

    def test_question_retrieval(self):
        for q in ("Where can I find trustworthy cybersecurity websites?", "Is the National Cyber Crime Reporting Portal an official government portal?",
                  "Which websites offer practice labs for beginners?", "Is BleepingComputer an official security advisory?"):
            top = [s.page for s in retrieve(q, k=3)]
            self.assertIn("websites", top, q)

    def test_documentation_counts_and_navigation_are_consistent(self):
        km = _read("knowledge.md")
        self.assertIn("lists all fifteen pages", km)
        self.assertIn("Learn (Security Learning Center, Courses, Roadmap, Internships, Websites)", km)
        self.assertNotIn("lists all twelve pages", km)
        nav = next(s for s in load_sections() if s.title == "Navigation sidebar and shield button")
        self.assertIn("Websites", nav.body)
        readme = _read("README.md")
        self.assertIn("all fifteen pages", readme)
        self.assertNotIn("all twelve pages", readme)
        self.assertIn("| Websites |", readme)
        self.assertIn("November 28, 2026", readme)
        arch = _read("docs/architecture.md")
        self.assertIn("## Websites", arch)
        self.assertIn("Security Learning Center, Courses, Roadmap, Internships, Websites, Settings & API Configuration", arch)
        self.assertIn("Platform, Analysis, QR Tools, Protect, Learn, System", arch)


if __name__ == "__main__":
    unittest.main()
