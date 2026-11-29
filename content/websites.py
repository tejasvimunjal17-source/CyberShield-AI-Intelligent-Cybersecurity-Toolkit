"""Cybersecurity websites directory: data and local search/filter logic. No Streamlit import, no network access.

Built from the approved Phase 5 dataset (PHASE5_PROGRESS.md, verified 2026-11-28). Rules for editing this file:

* Never guess a URL, price, free-access claim, certificate, feature, account rule or beginner level. Use
  "Not stated" / "Not verified" instead. Editorial judgements must say so in the text ("editorial judgement").
* Keep the distinctions: official advisory vs independent news; government resource vs private service;
  awareness resource vs complaint/reporting portal; public scanning service vs private analysis; authorised
  practice lab vs real systems; free vs freemium vs paid.
* Do not add a website without approval. Excluded in research: SANS Cyber Aces (retired 2023), picoctf.org,
  SecurityWeek, Microsoft Security Blog, Google Cloud Security Blog, Exploit Database, URLhaus, AbuseIPDB,
  Have I Been Pwned, cve.mitre.org (superseded by cve.org).
* A status of "Verified" means the organisation, domain and the claims shown were supported by official sources.
  No page was opened in a browser and no link was live-tested.
"""

from __future__ import annotations

from dataclasses import dataclass

LAST_VERIFIED = "2026-11-28"
ALL = "All"

VERIFIED, PARTIAL, ACCESS_LIMITED, PAID, UNVERIFIED = ("Verified", "Partially Verified", "Access Limited",
                                                      "Paid Service", "Unverified")
STATUSES = (VERIFIED, PARTIAL, ACCESS_LIMITED, PAID, UNVERIFIED)

K_ADVISORY = "Official advisory"
K_REPORTING = "Official government reporting portal"
K_GOV = "Official government service or information"
K_AWARE = "Official awareness resource"
K_NEWS = "Independent news"
K_RESEARCH = "Research database or knowledge base"
K_SCAN = "Public scanning or search service"
K_LEARN = "Learning platform or hub"
K_COMMUNITY = "Nonprofit or community resource"
K_LAB = "Practice lab or challenge platform"
KINDS = (K_ADVISORY, K_REPORTING, K_GOV, K_AWARE, K_NEWS, K_RESEARCH, K_SCAN, K_LEARN, K_COMMUNITY, K_LAB)

# Approved categories, in display order: (key, title, note)
CATEGORIES = (
    ("learning", "Learning", "Places to learn. Course details and costs are on the Courses page and are not repeated here."),
    ("news", "News and Official Advisories",
     "Independent news sites report and interpret events. Official advisories come from government agencies. They are different things."),
    ("research", "Research and Vulnerability Resources",
     "These are not equivalent tools: some are databases, some are knowledge bases and some are services. Read each card."),
    ("labs", "Practical Labs and Challenges",
     "Legal, purpose-built practice environments. Practise only inside the lab, never on real systems."),
    ("india", "Indian Cybersecurity and Digital Safety",
     "Official reporting portals are for reporting crime. Awareness websites only teach. Do not confuse them."),
)
CATEGORY_KEYS = tuple(k for k, _, _ in CATEGORIES)
CATEGORY_TITLES = tuple(t for _, t, _ in CATEGORIES)

SAFETY_WARNING = ("Use cybersecurity tools and practical labs only in authorised environments. Never test systems "
                  "without permission or upload confidential information to public scanning services.")
PUBLIC_SCAN_NOTE = ("Public scanning services may expose the files or information you give them. Never upload confidential "
                    "files, private documents or sensitive organisational data.")
NCRP_WARNING = ("Type the official address cybercrime.gov.in into your browser yourself. Fake copies of the portal exist, so do "
                "not follow links in messages. Never pay anyone to \"unblock\" a device.")
AWARENESS_NOTE = ("Awareness and education websites teach you; they do not take complaints. To report a cybercrime in India, "
                  "use the National Cyber Crime Reporting Portal (helpline 1930 for financial fraud).")

INTRO = ("This is a curated directory of cybersecurity websites. Each card says what the site is, who runs it, what is free or "
         "limited, and how well it was verified. It is not an endorsement, it does not promise jobs or certificates, and prices "
         "and access rules change, so always check the official site.")

LEGEND = (
    "**Verified**: the organisation, domain and the claims shown are supported by official sources.",
    "**Partially Verified**: identity is supported, but some details were not confirmed (the card says which).",
    "**Access Limited**: some content is free and some needs a paid plan, or free access is limited.",
    "**Paid Service / Unverified**: not used in this directory at present.",
    "**Not stated / Not verified**: the sources read did not say. Nothing has been assumed.",
    "**Editorial judgement**: a suggestion by this app, not a fact stated by the website.",
)

RECOMMENDATION_STEPS = (
    "Start with cybersecurity fundamentals (see the Roadmap and Courses pages).",
    "Learn networking and operating system basics.",
    "Explore security awareness and digital safety.",
    "Practise in authorised beginner labs.",
    "Read official security advisories.",
    "Explore vulnerability databases.",
    "Build a small practical learning portfolio of your own write-ups.",
    "Follow responsible disclosure and ethical security practices: report flaws to the owner and never exploit them.",
)
RECOMMENDATION_NOTE = "These steps are a suggested order, not a guarantee of any job or certification."

# Hosts allowed for official and source URLs. tests/test_websites.py also checks every URL against an explicit list.
HOSTS = frozenset({
    "www.netacad.com", "www.cisco.com", "skillsbuild.org", "learn.microsoft.com", "training.fortinet.com",
    "www.fortinet.com", "cloud.google.com", "blog.google", "owasp.org", "www.cisa.gov", "cisa.gov",
    "krebsonsecurity.com", "www.darkreading.com", "www.bleepingcomputer.com", "thehackernews.com",
    "attack.mitre.org", "www.cve.org", "nvd.nist.gov", "www.shodan.io", "www.virustotal.com", "tryhackme.com",
    "www.hackthebox.com", "help.hackthebox.com", "overthewire.org", "www.github.com", "cylabacademy.org",
    "portswigger.net", "cyberdefenders.org", "blueteamlabs.online", "securityblueteam.helpscoutdocs.com",
    "www.cert-in.org.in", "cybercrime.gov.in", "pib.gov.in", "static.pib.gov.in", "i4c.mha.gov.in",
    "www.csk.gov.in", "dbtindia.gov.in", "www.infosecawareness.in", "negd.gov.in", "sancharsaathi.gov.in",
    "rbi.org.in", "website.rbi.org.in", "www.npci.org.in",
})


@dataclass(frozen=True)
class Site:
    id: str
    name: str
    owner: str
    category: str                 # key in CATEGORY_KEYS
    kind: str                     # one of KINDS
    description: str
    purpose: str
    audience: str                 # intended audience / beginner suitability, with its basis
    access: str                   # free / freemium / paid, as far as verified
    official_url: str
    button_label: str
    source_url: str
    evidence: str                 # what kind of source supports this entry
    status: str                   # one of STATUSES
    account: str = "Not stated"
    hands_on: str = "Not applicable"
    credentials: str = "Not stated"
    commercial: bool = False
    caution: str = ""
    limits: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()
    last_verified: str = LAST_VERIFIED


_CISCO_FAQ = "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/support-technician/faq.html"
_DBT = ("https://dbtindia.gov.in/sites/default/files/Copy%20of%20Ministry%20of%20Science%20and%20Technology%20Department%20"
        "of%20Biotechnology%20%282%29-2.pdf")

SITES: tuple[Site, ...] = (
    # =============================================================== A. Learning
    Site("cisco-networking-academy", "Cisco Networking Academy", "Cisco", "learning", K_LEARN,
         "Cisco's learning programme: free self-paced pathways, instructor-led courses offered through academies, and separate paid exams.",
         "Networking and cybersecurity learning. See the Courses page for specific courses.",
         "Entry-level paths exist (details are on the Courses page).",
         "A mix of free self-paced paths, instructor-led courses through academies, and separate paid exams such as the CCST exam.",
         "https://www.netacad.com/", "Explore Learning Resources", _CISCO_FAQ, "Cisco's own pages (checked in Phase 2)", PARTIAL,
         hands_on="Not verified", credentials="Digital badges; exams are separate and paid",
         limits=("Course costs, durations and credentials are on the Courses page and are not repeated here.",),
         keywords=("networking", "cybersecurity", "netacad", "ccst")),
    Site("ibm-skillsbuild", "IBM SkillsBuild", "IBM", "learning", K_LEARN,
         "IBM's learning programme with cybersecurity courses and learning pathways.",
         "Free-to-register learning in technology skills. See the Courses page for specific courses.",
         "Not stated.",
         "Described as a free programme for registered learners. Availability can change.",
         "https://skillsbuild.org/", "Explore Learning Resources",
         "https://skillsbuild.org/college-students/course-catalog/cybersecurity-fundamentals", "IBM's own pages (checked in Phase 2)", PARTIAL,
         account="Registration required (registered learners)", hands_on="Not verified",
         credentials="IBM digital badges (not a professional certification)",
         limits=("Some IBM courses are limited to registered institutions and are not listed.",),
         keywords=("ibm", "skillsbuild", "cybersecurity", "badge")),
    Site("microsoft-learn", "Microsoft Learn", "Microsoft", "learning", K_LEARN,
         "Microsoft's learning platform with security, compliance and identity learning paths.",
         "Learning paths about Microsoft products and security concepts. See the Courses page for specific paths.",
         "Some learning paths are labelled Beginner by Microsoft.",
         "Free access is not stated on the pages reviewed. Certification exams (for example SC-900) are separate and paid.",
         "https://learn.microsoft.com/", "Explore Learning Resources",
         "https://learn.microsoft.com/en-us/training/paths/describe-concepts-of-security-compliance-identity/",
         "Microsoft's own pages (checked in Phase 2)", PARTIAL, hands_on="Not verified",
         credentials="No completion certificate verified",
         keywords=("microsoft", "security", "identity", "azure")),
    Site("fortinet-training-institute", "Fortinet Training Institute", "Fortinet", "learning", K_LEARN,
         "Fortinet's training institute, including an introductory cybersecurity pathway.",
         "Introductory cybersecurity training. See the Courses page for the pathway.",
         "Not stated.",
         "Fortinet's pages describe free self-paced training with digital badges. Exam terms were not verified.",
         "https://training.fortinet.com/", "Explore Learning Resources",
         "https://www.fortinet.com/training/cybersecurity-professionals.html", "Fortinet's own pages (checked in Phase 2)", PARTIAL,
         hands_on="Not verified", credentials="Digital badges; certification terms not verified",
         keywords=("fortinet", "fcf", "network security")),
    Site("google-skills", "Google Skills (includes Google Cloud Skills Boost content)", "Google", "learning", K_LEARN,
         "Google's learning platform. It combines content from Google Cloud, Google DeepMind, Grow with Google and Google for Education, and keeps the former Google Cloud Skills Boost content.",
         "Courses, labs and skill badges. Mostly AI and cloud topics; no free security course was verified.",
         "Beginner AI learning paths exist; these are not cybersecurity paths.",
         "Google describes extensive no-cost options alongside paid and credential items. Which items are free was not verified.",
         "https://cloud.google.com/learn", "Explore Learning Resources",
         "https://blog.google/outreach-initiatives/education/google-skills/", "Google's own announcement (October 2025)", ACCESS_LIMITED,
         account="Not verified", hands_on="Yes: hands-on labs (per Google)", credentials="Skill badges (per Google)",
         limits=("The platform's exact web address was not opened in this research, so the Google Cloud learning page is linked.",),
         keywords=("google", "cloud", "skills boost", "labs", "ai")),
    Site("owasp", "OWASP Foundation", "OWASP (nonprofit)", "learning", K_COMMUNITY,
         "A nonprofit foundation improving software security through open-source projects, global communities and education.",
         "Free software security projects, documentation and community. Its Top Ten list is its best-known project (secondary source).",
         "Mixed levels; not stated by OWASP.",
         "OWASP states that all its resources are free and open to everyone.",
         "https://owasp.org/", "Explore Learning Resources", "https://owasp.org/news/owasp-top-10-neocloud", "OWASP's own page", VERIFIED,
         account="No account stated for reading", hands_on="Not verified (no lab claims are made)", credentials="None stated",
         keywords=("owasp", "web security", "top ten", "application security")),
    # ========================================================= B. News and official advisories
    Site("cisa-advisories", "CISA Cybersecurity Alerts & Advisories", "CISA, U.S. Department of Homeland Security", "news", K_ADVISORY,
         "Official U.S. government alerts, analysis reports, cybersecurity advisories and industrial control system (ICS) advisories.",
         "Read official technical advisories about active threats and vulnerabilities.",
         "Technical, professional audience.", "Free public pages.",
         "https://www.cisa.gov/news-events/cybersecurity-advisories", "Read Security Advisories",
         "https://www.cisa.gov/news-events/cybersecurity-advisories", "CISA's own .gov page", VERIFIED, account="No login seen",
         limits=("U.S.-focused, including critical infrastructure and ICS.",),
         keywords=("advisory", "alert", "ics", "us government", "threat")),
    Site("krebs-on-security", "KrebsOnSecurity", "Brian Krebs (independent)", "news", K_NEWS,
         "Independent security news and investigations by the journalist Brian Krebs.",
         "Read in-depth security news. This is journalism, not an official advisory.",
         "General readers.", "Free to read; the site carries ads.",
         "https://krebsonsecurity.com/", "Read Security News", "https://krebsonsecurity.com/about/", "The site's own About page", VERIFIED,
         account="Not required to read; a mailing list is optional",
         limits=("News reporting. It is not an official advisory source.",), keywords=("news", "investigation", "fraud", "breach")),
    Site("dark-reading", "Dark Reading", "Informa TechTarget", "news", K_NEWS,
         "A cybersecurity news site and community for security professionals.",
         "Read security news and analysis. This is a news site, not an official advisory source.",
         "Security professionals.", "Access and paywall status were not stated.",
         "https://www.darkreading.com/", "Read Security News", "https://www.darkreading.com/about-us/d/d-id/1113937",
         "The site's own About page", VERIFIED,
         limits=("News reporting. It is not an official advisory source.",), keywords=("news", "analysis", "professionals")),
    Site("bleepingcomputer", "BleepingComputer", "Bleeping Computer LLC (per a secondary source)", "news", K_NEWS,
         "A technology and security news site with computer-help forums.",
         "Read security news. This is a news site, not an official advisory source.",
         "General and technical readers.", "Not stated. Forum registration is optional (secondary source).",
         "https://www.bleepingcomputer.com/", "Read Security News",
         "https://www.bleepingcomputer.com/news/security/ransomware-gangs-team-up-to-form-extortion-cartel/",
         "The site's own article pages and bylines (no About page read)", PARTIAL,
         limits=("News reporting. It is not an official advisory source.", "Ownership comes from a secondary source."),
         keywords=("news", "ransomware", "malware", "forums")),
    Site("the-hacker-news", "The Hacker News", "The Hacker News (independent outlet)", "news", K_NEWS,
         "An independent cybersecurity news outlet.",
         "Read security news. This is a news site, not an official advisory source.",
         "General and technical readers.", "Free-to-read was not stated. A newsletter is optional.",
         "https://thehackernews.com/", "Read Security News", "https://thehackernews.com/p/about-us.html",
         "The site's own About page", VERIFIED,
         limits=("News reporting. It is not an official advisory source.", "Its own marketing claims are not repeated here."),
         keywords=("news", "threat intelligence", "vulnerabilities")),
    # =========================================== C. Research and vulnerability resources
    Site("mitre-attack", "MITRE ATT&CK", "MITRE", "research", K_RESEARCH,
         "A knowledge base of adversary tactics and techniques. CISA and FBI advisories cite it.",
         "Understand how attackers operate so defenders can describe and detect their behaviour.",
         "Intermediate (editorial judgement; not stated by the source).", "Described as a free knowledge base (secondary source).",
         "https://attack.mitre.org/", "Open Research Resource", "https://www.cisa.gov/news-events/cybersecurity-advisories",
         "CISA and FBI advisories (for example AA23-074A) cite this address; the advisory file itself is not linked", PARTIAL,
         account="None stated", limits=("MITRE's own pages were not read; the address and role come from government advisories.",),
         keywords=("attack", "tactics", "techniques", "framework")),
    Site("cve-program", "CVE Program", "MITRE (sponsored by CISA)", "research", K_RESEARCH,
         "The catalogue of CVE identifiers for publicly disclosed vulnerabilities. Its mission is to identify, define and catalog them.",
         "Look up the standard identifier for a known vulnerability. It is a catalogue, not a scanner.",
         "Intermediate (editorial judgement; not stated by the source).", "Public; not stated whether free to use in every way.",
         "https://www.cve.org/About/Overview", "Open Research Database", "https://cisa.gov/known-exploited-vulnerabilities",
         "CISA's own page citing cve.org; the cve.org site", VERIFIED, account="Not stated",
         limits=("cve.org is the current address; the older cve.mitre.org address is not used.",), keywords=("cve", "vulnerability", "identifier")),
    Site("nvd", "National Vulnerability Database (NVD)", "NIST (U.S. Department of Commerce)", "research", K_RESEARCH,
         "A U.S. government database that adds product and severity information to CVE records (secondary sources).",
         "Look up details and severity scores for known vulnerabilities.",
         "Intermediate (editorial judgement; not stated by the source).", "Public U.S. government data (not stated on the page read).",
         "https://nvd.nist.gov/", "Open Research Database", "https://nvd.nist.gov/general/cve-process", "NIST's own .gov page", PARTIAL,
         account="None stated", keywords=("nvd", "cvss", "severity", "nist")),
    Site("cisa-kev", "CISA Known Exploited Vulnerabilities Catalog", "CISA", "research", K_RESEARCH,
         "CISA's catalogue of vulnerabilities known to be exploited. CISA's page explains the criteria for adding entries.",
         "See which vulnerabilities attackers are actively using, to decide what to fix first.",
         "Professional-leaning (editorial judgement).", "Free public government resource.",
         "https://www.cisa.gov/known-exploited-vulnerabilities-catalog", "Open Research Database",
         "https://cisa.gov/known-exploited-vulnerabilities", "CISA's own .gov page", VERIFIED,
         keywords=("kev", "exploited", "vulnerabilities", "catalog")),
    Site("shodan", "Shodan", "Shodan", "research", K_SCAN,
         "A commercial search engine for internet-connected devices. CISA and FBI describe it as an engine that can be used to identify vulnerable devices connected to the internet.",
         "Search for devices that are exposed to the internet.",
         "Advanced; use with caution (editorial judgement).", "Pricing and free limits were not verified.",
         "https://www.shodan.io/", "Open Research Resource", "https://www.cisa.gov/news-events/cybersecurity-advisories",
         "A CISA and FBI advisory (AA20-258A) describes the service; the advisory file itself is not linked", PARTIAL,
         account="Not verified", commercial=True,
         caution="Only look at devices and networks you own or are authorised to assess. Results can reveal sensitive systems.",
         limits=("Shodan's own pages were not read; the description comes from a government advisory.",),
         keywords=("search engine", "internet", "devices", "exposure")),
    Site("virustotal", "VirusTotal", "VirusTotal", "research", K_SCAN,
         "A public service that checks files, URLs and hashes against many security engines. This app's URL Scanner, File Hash Analyzer and QR Code Security Analyzer use it.",
         "Check whether a link, file hash or file is known to be malicious.",
         "Beginner-friendly results, but verdicts need careful reading (editorial judgement).",
         "Free public API with limits (4 requests a minute, 500 a day, non-commercial) according to this project's documentation, not independently verified.",
         "https://www.virustotal.com/", "Open Research Resource", "https://www.virustotal.com/",
         "This project's own code and documentation (not an independent source)", PARTIAL, account="Not verified",
         caution=PUBLIC_SCAN_NOTE + " Looking up a hash or URL is different from uploading a file.",
         limits=("Facts about limits come from this project's documentation.",),
         keywords=("scan", "malware", "hash", "url", "antivirus")),
    # =================================================== D. Practical labs and challenges
    Site("tryhackme", "TryHackMe", "TryHackMe", "labs", K_LAB,
         "A browser-based hands-on learning platform with free and paid tiers.",
         "Practise security skills in guided, controlled labs.",
         "Beginner-oriented (TryHackMe's own claim).", "A free tier plus paid subscriptions. No prices are stated here.",
         "https://tryhackme.com/", "Access Practice Labs", "https://tryhackme.com/compare/hackthebox", "TryHackMe's own pages", ACCESS_LIMITED,
         account="An account is needed (details not verified)", hands_on="Yes (TryHackMe's own pages)", commercial=True,
         credentials="Paid practical certifications (SEC1, SAL1, PT1 per its own page); completion certificates on paid plans (its blog)",
         limits=("Its comparison page is marketing material written by TryHackMe.",), keywords=("labs", "rooms", "hands-on", "ctf")),
    Site("hack-the-box", "Hack The Box (Labs and Academy)", "Hack The Box", "labs", K_LAB,
         "A hands-on cybersecurity platform. Labs and Academy are separate products.",
         "Practise in labs and learn through the Academy's guided courses.",
         "Assumes some IT knowledge (third-party view). A Starting Point area is for beginners (its own pricing page).",
         "A limited free Labs tier and some free Academy courses exist. Labs and Academy are separate paid subscriptions. No prices are stated here.",
         "https://www.hackthebox.com/", "Access Practice Labs", "https://help.hackthebox.com/en/articles/7257535-htb-labs-subscriptions",
         "Hack The Box's own help centre and pages", ACCESS_LIMITED, account="Account required", hands_on="Yes (its own pages)",
         commercial=True, credentials="Certifications and exam vouchers exist (its own blog)",
         limits=("Plans and prices change; its blog announced Academy pricing changes in September 2026.",),
         keywords=("labs", "academy", "ctf", "machines")),
    Site("overthewire", "OverTheWire", "The OverTheWire community", "labs", K_LAB,
         "Wargames offered by the OverTheWire community to learn and practise security concepts as games.",
         "Practise command-line and security concepts in purpose-built games.",
         "The Bandit game is aimed at beginners (third-party guides).", "Described as free by ESET WeLiveSecurity (secondary). Account and pricing not verified.",
         "https://overthewire.org/wargames/", "Access Practice Labs", "https://www.github.com/OverTheWireOrg/OverTheWire-website",
         "The project's own repository and a secondary source", PARTIAL, hands_on="Yes: purpose-built wargames (its own wording)",
         limits=("overthewire.org itself was not read directly.", "Third-party guides say the games are played over SSH."),
         keywords=("wargames", "bandit", "linux", "command line")),
    Site("cylab-security-academy", "CyLab Security Academy", "Carnegie Mellon University CyLab", "labs", K_LAB,
         "A free cybersecurity education program built around hands-on Capture the Flag challenges. Third-party sources identify it as the continuation of the picoCTF platform; this site does not use that name.",
         "Learn security through Capture the Flag challenges in a controlled environment.",
         "Learners from school level (its own wording about a high school competition).", "Free (its own wording).",
         "https://cylabacademy.org/", "Access Practice Labs", "https://cylabacademy.org/about.html", "The site's own About page", VERIFIED,
         account="Sign-up and log-in", hands_on="Yes: Capture the Flag challenges",
         limits=("The link to picoCTF is stated only by third-party sources.",), keywords=("ctf", "capture the flag", "carnegie mellon", "picoctf")),
    Site("portswigger-web-security-academy", "Web Security Academy", "PortSwigger", "labs", K_LAB,
         "Free online web security training with learning paths and deliberately vulnerable labs run by PortSwigger, the makers of Burp Suite.",
         "Learn how web vulnerabilities work and practise safely in PortSwigger's own labs.",
         "A beginner's guide and learning paths exist (its own pages).",
         "PortSwigger states the Academy is free. Burp Suite Professional and the Burp Suite Certified Practitioner exam are separate paid products; no prices are stated here.",
         "https://portswigger.net/web-security", "Access Practice Labs", "https://portswigger.net/web-security", "PortSwigger's own pages", VERIFIED,
         account="A free account tracks progress; whether labs open without one was not verified",
         hands_on="Yes: labs provided by PortSwigger", credentials="The Certified Practitioner exam is separate and paid",
         keywords=("web security", "burp suite", "labs", "sql injection")),
    Site("cyberdefenders", "CyberDefenders", "CyberDefenders", "labs", K_LAB,
         "A blue-team (defensive) training platform with simulated incident investigations.",
         "Practise investigating incidents as a defender.",
         "Not stated (third parties say it tests rather than teaches).", "Free labs plus premium labs and paid plans. No prices are stated here.",
         "https://cyberdefenders.org/", "Access Practice Labs", "https://cyberdefenders.org/labs", "CyberDefenders' own pages", ACCESS_LIMITED,
         account="Not verified", hands_on="Yes: simulated incident investigations", commercial=True,
         credentials="Paid CCDL certifications (its own blog)", keywords=("blue team", "soc", "forensics", "investigation")),
    Site("blue-team-labs-online", "Blue Team Labs Online", "Security Blue Team", "labs", K_LAB,
         "A gamified defensive lab platform with simulated investigations.",
         "Practise defensive investigation skills.",
         "Not for complete beginners (third-party view).", "Lots of free challenges plus a paid subscription (its help centre). No prices are stated here.",
         "https://blueteamlabs.online", "Access Practice Labs", "https://securityblueteam.helpscoutdocs.com/article/18-blue-team-labs-online",
         "The company's own help centre", ACCESS_LIMITED, account="Not verified", hands_on="Yes: simulated defensive investigations",
         commercial=True, credentials="A BTL1 certification is a separate paid product (third-party source)",
         limits=("A rebrand of the company to Centri is reported by third parties only and is not confirmed.",),
         keywords=("blue team", "defensive", "incident", "btlo")),
    # ======================================================= E. Indian resources
    Site("cert-in", "CERT-In (Indian Computer Emergency Response Team)", "Ministry of Electronics and IT (MeitY), Government of India", "india", K_ADVISORY,
         "India's national agency for cyber incident response. It issues alerts, vulnerability notes and advisories and handles incident reporting.",
         "Read official Indian cybersecurity advisories and learn about reporting incidents to CERT-In.",
         "Technical advisories for professionals.", "Public government website.",
         "https://www.cert-in.org.in/", "Read Security Advisories",
         "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/jan/doc2026123764501.pdf", "Indian government (PIB) documents", VERIFIED,
         limits=("To report a crime as a citizen, use the National Cyber Crime Reporting Portal.",),
         keywords=("advisory", "incident", "meity", "india", "alerts")),
    Site("ncrp", "National Cyber Crime Reporting Portal (NCRP)", "Ministry of Home Affairs / I4C, Government of India", "india", K_REPORTING,
         "The official government portal where the public can report cybercrime. It has a special focus on crimes against women and children. Helpline 1930 is for financial fraud.",
         "Report a cybercrime. This is a complaint portal, not an education site.",
         "Citizens.", "A government reporting portal.",
         "https://cybercrime.gov.in", "Open Official Reporting Portal", "https://pib.gov.in/PressReleasePage.aspx?PRID=2241336",
         "Indian government (PIB, Parliament and Navy) documents", VERIFIED,
         caution=NCRP_WARNING, limits=("The Indian Cyber Crime Coordination Centre (I4C) has warned about fake copies of this portal.",),
         keywords=("report", "cybercrime", "complaint", "fraud", "1930", "police")),
    Site("i4c", "Indian Cyber Crime Coordination Centre (I4C)", "Ministry of Home Affairs, Government of India", "india", K_GOV,
         "I4C is an attached office of the Ministry of Home Affairs set up to deal with cybercrime in a coordinated way (per a PIB press release). PIB documents cite the linked page as a source on cybercrime categories, including online financial fraud.",
         "Learn about categories of cybercrime. To report a cybercrime, use the National Cyber Crime Reporting Portal.",
         "Citizens.", "A government information page.",
         "https://i4c.mha.gov.in/cyber-crime-categories.aspx", "Open I4C Cybercrime Categories Page",
         "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/oct/doc2025108660701.pdf", "Indian government (PIB) documents", PARTIAL,
         caution="To report a cybercrime, use the National Cyber Crime Reporting Portal, not this page.",
         limits=("Page-level limitation: this page was not opened, and its current content and availability are not confirmed.",
                 "The organisation and its role are supported by PIB; the page is verified only as an address cited by PIB."),
         keywords=("i4c", "cybercrime", "categories", "financial fraud", "ministry of home affairs")),
    Site("cyber-swachhta-kendra", "Cyber Swachhta Kendra (Botnet Cleaning and Malware Analysis Centre)", "CERT-In (MeitY), Government of India", "india", K_GOV,
         "CERT-In's Botnet Cleaning and Malware Analysis Centre. Government answers say it provides free removal tools and security tips. It is not a complaint portal.",
         "Find free tools and best practices to clean malware and protect your devices.",
         "Citizens (basic).", "Government answers describe free tools.",
         "https://www.csk.gov.in/", "Open Official Website", _DBT, "Indian government documents", VERIFIED,
         limits=("A technical and awareness service. To report a crime, use the National Cyber Crime Reporting Portal.",),
         keywords=("botnet", "malware removal", "tools", "csk", "cert-in")),
    Site("infosecawareness", "Information Security Education and Awareness (infosecawareness.in)", "MeitY, Government of India", "india", K_AWARE,
         "A MeitY awareness portal with material for children, parents and general users (per a Lok Sabha answer).",
         "Learn safe online habits. This is an awareness resource, not a reporting portal.",
         "Beginners and families.", "Public government website.",
         "https://www.infosecawareness.in/", "Open Official Website",
         "https://negd.gov.in/wp-content/uploads/2025/12/Press-Release_Press-Information-Bureau2-4.pdf", "Indian government (PIB) documents", VERIFIED,
         limits=(AWARENESS_NOTE,), keywords=("awareness", "children", "parents", "safe online", "meity")),
    Site("sanchar-saathi", "Sanchar Saathi", "Department of Telecommunications, Government of India", "india", K_GOV,
         "A Department of Telecommunications portal for mobile-user safety, referenced by PIB. Specific services were not confirmed on official pages read, so none are listed.",
         "A government portal for mobile and telecom safety. Check the portal for the services it offers.",
         "Citizens.", "A government portal; costs not stated.",
         "https://sancharsaathi.gov.in/", "Open Official Website",
         "https://static.pib.gov.in/WriteReadData/specificdocs/documents/2025/dec/doc2025122715201.pdf", "Indian government (PIB) documents", PARTIAL,
         limits=("Its individual services were not verified, so they are not described here.",),
         keywords=("telecom", "mobile", "sim", "dot")),
    Site("rbi-kehta-hai", "RBI public awareness and financial education", "Reserve Bank of India", "india", K_AWARE,
         "Reserve Bank of India awareness material on safe digital banking and financial fraud, including its RBI Kehta Hai initiative.",
         "Learn how to avoid banking and payment fraud. This is an awareness resource.",
         "Citizens.", "Public information.",
         "https://rbi.org.in/web/rbi/financial-education", "Open Official Website",
         "https://website.rbi.org.in/web/rbi/rbi-kehta-hai/raju-and-forty-thieves", "RBI's own pages", PARTIAL,
         limits=("Complaint filing with the RBI is a separate service and is not listed here.", AWARENESS_NOTE),
         keywords=("rbi", "banking", "fraud", "kehta hai", "financial education")),
    Site("npci", "NPCI (UPI safety awareness)", "National Payments Corporation of India", "india", K_AWARE,
         "NPCI runs UPI safety and awareness campaigns (per its own press release). NPCI is a payments organisation, not a complaint portal.",
         "Learn safe UPI practices. This is an awareness resource.",
         "Citizens.", "Public information.",
         "https://www.npci.org.in/", "Open Official Website", "https://www.npci.org.in/", "NPCI's own press release (the PDF is not linked)", PARTIAL,
         limits=(AWARENESS_NOTE,), keywords=("upi", "payments", "npci", "fraud", "safety")),
)

SITE_IDS = tuple(s.id for s in SITES)


def site_by_id(site_id: str) -> Site | None:
    return next((s for s in SITES if s.id == site_id), None)


def category_title(key: str) -> str:
    return next(t for k, t, _ in CATEGORIES if k == key)


def filter_sites(sites=SITES, query: str = "", category: str = ALL, kind: str = ALL, status: str = ALL) -> list[Site]:
    """Local search and filters. Every typed word must appear in the name, owner, type or keywords."""
    words = [w for w in (query or "").lower().split() if w]
    out = []
    for s in sites:
        hay = " ".join((s.name, s.owner, s.kind, *s.keywords)).lower()
        if words and not all(w in hay for w in words):
            continue
        if category != ALL and category_title(s.category) != category:
            continue
        if kind != ALL and s.kind != kind:
            continue
        if status != ALL and s.status != status:
            continue
        out.append(s)
    return out


def sites_by_category(sites) -> list[tuple[str, str, str, list[Site]]]:
    """(key, title, note, sites) per category in display order, omitting empty categories."""
    grouped = [(k, t, n, [s for s in sites if s.category == k]) for k, t, n in CATEGORIES]
    return [g for g in grouped if g[3]]
